# -*- rpm-spec -*-

%global python3_pkgversion 39
%global python3_cmdversion 3.9

%define build_number MAKE_FILE_BUILD_NUMBER_SEARCH
%define var_dir /var/opt/belledonne-communications
%define opt_dir /opt/belledonne-communications/share/flexisip-ccmp
%define etc_dir /etc/flexisip-ccmp
%define unit_dir /usr/lib/systemd/system

# apache username/conf path selection
%bcond_with deb

%if %{with deb}
    %define web_user www-data
%else
    %define web_user apache
%endif

Name:           bc-flexisip-ccmp
Version:        MAKE_FILE_VERSION_SEARCH
Release:        %{build_number}%{?dist}
Summary:        REST API to manage Flexisip conferences.

Group:          Applications/Communications
License:        GPL
URL:            http://www.linphone.org
Source0:        flexisip-ccmp.tar.gz

Requires: python%{python3_pkgversion}, python%{python3_pkgversion}-pip, alsa-lib, pulseaudio-libs, rsync, libv4l, mysql-libs, logrotate

BuildRequires: systemd-rpm-macros


#https://wiki.mageia.org/en/Packaging_problems_and_solutions#Empty_Debug_Files
%global debug_package %{nil}

%description
Python fastapi server for Linphone providing module for conferences management.

# --- Prepare the sources for building
%prep
%setup -n flexisip-ccmp # Set the name of the build directory

# --- Create the software
%install
rm -rf "$RPM_BUILD_ROOT"
mkdir -p "$RPM_BUILD_ROOT%{opt_dir}"
mkdir -p "$RPM_BUILD_ROOT%{unit_dir}"
mkdir -p "$RPM_BUILD_ROOT%{etc_dir}"
mkdir -p $RPM_BUILD_ROOT/etc/logrotate.d

cp -R flexisipccmp "$RPM_BUILD_ROOT%{opt_dir}" # Copy the src files
cp -R xml_schema "$RPM_BUILD_ROOT%{opt_dir}" # Copy the xml_schema files
cp README* "$RPM_BUILD_ROOT%{opt_dir}/" # Copy the readme
cp pyproject.toml "$RPM_BUILD_ROOT%{opt_dir}/" # Copy the pyproject

cp flexisip-ccmp.service "$RPM_BUILD_ROOT%{unit_dir}" # Copy the service file

cp flexisipCCMP.conf "$RPM_BUILD_ROOT%{etc_dir}/" # Copy the configuration file
cp flexisipCCMP-gunicorn.conf.py "$RPM_BUILD_ROOT%{etc_dir}/" # Copy the configuration file of the gunicorn server

cp logrotate.d/flexisip-ccmp "$RPM_BUILD_ROOT/etc/logrotate.d/" # Copy the logrotate file

# --- Post install
%posttrans
mkdir -p %{var_dir}/log/flexisip-ccmp # Create the log folder 
chown -R %{web_user}:%{web_user} %{var_dir}/log
chown -R %{web_user}:%{web_user} %{var_dir}/log/flexisip-ccmp
mkdir -p /root/.local/share/linphone # Create the database folder when using local database
chown -R %{web_user}:%{web_user} /root/.local/share/linphone
# if selinux is installed on the system (even if not enabled)
which setsebool > /dev/null 2>&1
if [ $? -eq 0 ] ; then
    semanage fcontext -a -t var_log_t /var/opt/belledonne-communications/log || :
    semanage fcontext -a -t var_log_t "/var/opt/belledonne-communications/log/flexisip-ccmp(/.*)?" || :
    restorecon /var/opt/belledonne-communications/log || :
    restorecon -R /var/opt/belledonne-communications/log/flexisip-ccmp || :
fi
%systemd_post flexisip-ccmp.service

# Create the venv
mkdir -p %{opt_dir}/flexisip-ccmp-venv # Create the folder where to put the venv
python%{python3_cmdversion} -m venv %{opt_dir}/flexisip-ccmp-venv
source %{opt_dir}/flexisip-ccmp-venv/bin/activate
python%{python3_cmdversion} -m pip install %{opt_dir}/.
deactivate

%preun
%systemd_preun flexisip-ccmp.service

%postun
which setsebool > /dev/null 2>&1
if [ $? -eq 0 ] ; then
  semanage fcontext -d -t httpd_log_t "/var/opt/belledonne-communications/log/flexisip-ccmp(/.*)?" 2>/dev/null || :
  #Applying selinux modifications on uninstall. Not Applying them on upgrade as they will be by new package
  if [ $1 == 0 ] ; then
    restorecon -R /var/opt/belledonne-communications/log/flexisip-ccmp || :
  fi
fi
%systemd_postun_with_restart flexisip-ccmp.service


# --- Install paquet files
%files
%{opt_dir}
%config /etc/logrotate.d/flexisip-ccmp
%config(noreplace) %{etc_dir}/flexisipCCMP.conf
%config(noreplace) %{etc_dir}/flexisipCCMP-gunicorn.conf.py
%{unit_dir}/flexisip-ccmp.service

%clean
rm -rf "$RPM_BUILD_ROOT"