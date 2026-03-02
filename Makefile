OUTPUT_DIR = ${CURDIR}
GIT_DESCRIBE = $(shell sh -c "git describe --long" 2>/dev/null)

DESCRIBE_PARTS = $(subst -, ,$(GIT_DESCRIBE))
VERSION_TAG = $(word 1,$(DESCRIBE_PARTS))
STATUS_TAG = $(word 2,$(DESCRIBE_PARTS))
STATUS_DISTANCE_TAG = $(word 3,$(DESCRIBE_PARTS))
COMMIT_HASH_TAG = $(word 4,$(DESCRIBE_PARTS))
CLEAN_COMMIT_HASH_TAG = $(COMMIT_HASH_TAG:g%=%)

package-semvers:
	mkdir -p build
	cp flexisip-ccmp.spec flexisip-ccmp.spec.run
	sed -i 's/MAKE_FILE_VERSION_SEARCH/$(VERSION_TAG)/g' $(CURDIR)/flexisip-ccmp.spec.run
	cp pyproject.toml pyproject.toml.run
	sed -i 's/MAKE_FILE_VERSION_SEARCH/$(VERSION_TAG)/g' $(CURDIR)/pyproject.toml.run
	cp flexisipccmp/flexisipCCMP.conf $(CURDIR)/flexisipCCMP.conf.run
	sed -i '/log_path=.*/c\log_path=\/var\/opt\/belledonne-communications\/log\/flexisip-ccmp' $(CURDIR)/flexisipCCMP.conf.run # Set the logging folder
	cp flexisip-ccmp.service $(CURDIR)/flexisip-ccmp.service.run
	sed -i 's/WorkingDirectory=.*/WorkingDirectory=\/opt\/belledonne-communications\/share\/flexisip-ccmp/' $(CURDIR)/flexisip-ccmp.service.run
	sed -i 's/ExecStart=.*\/bin\/gunicorn/ExecStart=\/opt\/belledonne-communications\/share\/flexisip-ccmp\/flexisip-ccmp-venv\/bin\/gunicorn/' $(CURDIR)/flexisip-ccmp.service.run

ifneq (,$(filter alpha beta,$(STATUS_TAG)))
	sed -i 's/MAKE_FILE_BUILD_NUMBER_SEARCH/0.$(STATUS_TAG).$(STATUS_DISTANCE_TAG)+$(CLEAN_COMMIT_HASH_TAG)/g' $(CURDIR)/flexisip-ccmp.spec.run
else
	sed -i 's/MAKE_FILE_BUILD_NUMBER_SEARCH/1/g' $(CURDIR)/flexisip-ccmp.spec.run
endif

cleanup-package-semvers:
	rm flexisip-ccmp.spec.run
	rm flexisipCCMP.conf.run
	rm flexisip-ccmp.service.run
	rm pyproject.toml.run

package-common:
	rm -rf $(OUTPUT_DIR)/flexisip-ccmp
	mkdir -p $(OUTPUT_DIR)/flexisip-ccmp/flexisipccmp
	mkdir -p $(OUTPUT_DIR)/rpmbuild/SPECS
	mkdir -p $(OUTPUT_DIR)/rpmbuild/SOURCES

	# CCMP
	find flexisipccmp -name '*.py' -exec cp --parents -prv '{}' '$(OUTPUT_DIR)/flexisip-ccmp/' ';'
	sed -i '/configPath =.*/c\configPath ="\/etc/flexisip-ccmp"' $(OUTPUT_DIR)/flexisip-ccmp/flexisipccmp/Utils/ConfigUtils.py
	find flexisipccmp -name '*.xml' -exec cp --parents -prv '{}' '$(OUTPUT_DIR)/flexisip-ccmp/' ';'
	cp -R flexisipCCMP.conf.run $(OUTPUT_DIR)/flexisip-ccmp/flexisipCCMP.conf
	cp -R --parents xml_schema/* $(OUTPUT_DIR)/flexisip-ccmp/
	cp flexisipCCMP-gunicorn.conf.py $(OUTPUT_DIR)/flexisip-ccmp/
	cp README.md $(OUTPUT_DIR)/flexisip-ccmp/
	cp pyproject.toml.run $(OUTPUT_DIR)/flexisip-ccmp/pyproject.toml
	cp flexisip-ccmp.service.run $(OUTPUT_DIR)/flexisip-ccmp/flexisip-ccmp.service

	# General
	cp flexisip-ccmp.spec.run $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	cp -R logrotate.d/ $(OUTPUT_DIR)/flexisip-ccmp/

	tar cvf flexisip-ccmp.tar.gz -C $(OUTPUT_DIR) flexisip-ccmp
	mv flexisip-ccmp.tar.gz $(OUTPUT_DIR)/rpmbuild/SOURCES/flexisip-ccmp.tar.gz

package-el8-only:
	sed -i '/%global python3_pkgversion/c\%global python3_pkgversion 39' $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec	
	# Use mariadb v1.0.11 that use gcc because mariadb-connector-c-devel is too old on this OS
	sed -i 's/\(Requires:.*\)/\1, gcc/' $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	sed -i 's/"mariadb>=.*"/"mariadb==1.0.11"/' $(OUTPUT_DIR)/flexisip-ccmp/pyproject.toml

package-el9-only:
	sed -i '/%global python3_pkgversion/c\%global python3_pkgversion 3.9' $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	# Use mariadb v1.1.4 that use gcc because mariadb-connector-c-devel is too old on this OS
	sed -i 's/\(Requires:.*\)/\1, gcc/' $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	sed -i 's/"mariadb>=.*"/"mariadb==1.1.4"/' $(OUTPUT_DIR)/flexisip-ccmp/pyproject.toml

package-end-common:
	rm -rf $(OUTPUT_DIR)/flexisip-ccmp
	rm -rf $(OUTPUT_DIR)/rpmbuild/SPECS $(OUTPUT_DIR)/rpmbuild/SOURCES $(OUTPUT_DIR)/rpmbuild/SRPMS $(OUTPUT_DIR)/rpmbuild/BUILD $(OUTPUT_DIR)/rpmbuild/BUILDROOT


rpm-el9-only:
	rpmbuild -v -bb --define 'dist .el9' --define '_topdir $(OUTPUT_DIR)/rpmbuild' --define "_rpmdir $(OUTPUT_DIR)/rpmbuild" $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	@echo "📦✅ RPM el9 Package Created"

rpm-el8-only:
	rpmbuild -v -bb --define 'dist .el8' --define '_topdir $(OUTPUT_DIR)/rpmbuild' --define "_rpmdir $(OUTPUT_DIR)/rpmbuild" $(OUTPUT_DIR)/rpmbuild/SPECS/flexisip-ccmp.spec
	@echo "📦✅ RPM el8 Package Created"

rpm-cleanup:
	@echo "🧹 Cleanup"
	mv rpmbuild/*/*.rpm build/.
	rm -r rpmbuild



rpm-el9: package-semvers package-common package-el9-only rpm-el9-only rpm-cleanup cleanup-package-semvers package-end-common

rpm-el8: package-semvers package-common package-el8-only rpm-el8-only rpm-cleanup cleanup-package-semvers package-end-common


.PHONY: rpm