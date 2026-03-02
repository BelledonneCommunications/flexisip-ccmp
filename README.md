# Flexisip CCMP

This project is an implementation of the CCMP using a Conference Control Server.

[![Release Badge](https://gitlab.linphone.org/BC/public/flexisip-ccmp/-/badges/release.svg)]()
[![Pipeline badge](https://gitlab.linphone.org/BC/public/flexisip-ccmp/badges/master/pipeline.svg)](https://gitlab.linphone.org/BC/public/flexisip-ccmp/-/pipelines/master/latest)
[![Coverage](https://gitlab.linphone.org/BC/public/flexisip-ccmp/badges/master/coverage.svg)]()

## License

Copyright © Belledonne Communications

The software products developed in the context of the Linphone project are dual licensed, and are available either :

 - under a [GNU/AGPLv3 license](https://www.gnu.org/licenses/agpl-3.0.html), for free (open source). Please make sure that you understand and agree with the terms of this license before using it (see LICENSE.txt file for details). AGPLv3 is choosen over GPLv3 because linphone-sdk can be used to create server-side applications, not just client-side ones. Any product incorporating linphone-sdk to provide a remote service then has to be licensed under AGPLv3.
 For a client-side product, the "remote interaction" clause of AGPLv3 being irrelevant, the usual terms GPLv3 terms do apply (the two licences differ by this only clause).

 - under a proprietary license, for a fee, to be used in closed source applications. Contact [Belledonne Communications](https://www.linphone.org/contact) for any question about costs and services.

 **For more information about de third-party licences, please see the [Licensing: GPL third parties versus non GPL third parties](#licensing-gpl-third-parties-versus-non-gpl-third-parties) section


## Dependencies

The following tools must be installed on the machine:
- **linphone** check [Gitlab Linphone SDK](https://gitlab.linphone.org/BC/public/linphone-sdk) to generate the sdk with the wheel and install it - [dual licensed](https://gitlab.linphone.org/BC/public/linphone-sdk)
- **python** >= 3.9 - PSFL
- **fastapi** (use `pip install fastapi` or `pip3 install fastapi`) - MIT
- **fastapi-utils** (use `pip install fastapi-utils` or `pip3 install fastapi-utils`) - MIT
- **starlette** (use `pip install starlette` or `pip3 install starlette`) - BSD
- **pydantic** (use `pip install pydantic` or `pip3 install pydantic`) - MIT
- **uvicorn** tool to run the server *ONLY FOR DEVELOPMENT* (use `pip install uvicorn` or `pip3 install uvicorn`) - BSD 3-Clause
- **gunicorn** tool to run the server *ONLY FOR DEPLOYMENT* (use `pip install gunicorn` or `pip3 install gunicorn`) - 
- **uvicorn-worker** tool to run the server *ONLY FOR DEPLOYMENT* (use `pip install uvicorn-worker` or `pip3 install uvicorn-worker`) -
- **icalendar** to read and create icalendar events (use `pip install icalendar` or `pip3 install icalendar`) - BSD
- **lxml** to generate xml response with namespace (use `pip install lxml` or `pip3 install lxml`). If you want lxml stub, install also **lxml-stubs** - BSD-3-Clause
- **python-keycloak** to use bearer keycloak authentication (use `pip install python-keycloak` or `pip3 install python-keycloak`) - MIT
- **PyJWT** to decode tokens (use `pip install PyJWT` or `pip3 install PyJWT`) - MIT

All requirements for deployment could be installed using the [pyproject.toml](./pyproject.toml) file: `pip install .`

## Deployment

Some parts are actually available for this server to help you to deploy it :

* A RPM package for rocky9 :
  * Use the command `make rpm-el9` to build the rpm package
  * On a rocky9 machine, you need to have installed: `httpd`, `systemd` and have enabled the repo `crb` (`dnf config-manager --set-enabled crb`)
  * Install the rpm package with dnf (`dnf install <rpmFilePath>`)
  * Update the config if needed
  * Start the systemd service (`systemctl start flexisip-ccmp`)
* A service file [flexisip-ccmp.service](./flexisip-ccmp.service) is available to create a systemd service for Linux. See [https://systemd.io](https://systemd.io) if you need more information about systemd
* **Obsolete** An ansible playbook [rocky9_playbook.yml](./ansible/rocky9_playbook) if you want to deploy on a rocky9 platform. To use it, you need to :
  * Have a rocky9 platform named "flexisipCCMPServer" in your ansible host configuration
  * Specify the python wrapper of the SDK to download at the task `Download the last wrapper`
  * Change the name of the python wrapper with the correct one at the task `Install the downloaded wheel`

## Documentation

A documentation automatically generated about the API is available at the URL `<uvicornServerURL>/docs`. This documentation is useful for JSON and CCMP requests. You can also refer to [RFC6503](https://www.rfc-editor.org/rfc/rfc6503.html) for CCMP requests.

**Note:** You need to have a running server to see this documentation.

### Known limitations / bugs

- SSO is only compatible with Keycloak. Target: OpenID Connect
- In some case, the position of the arguments in the request xml body create an error even if all fields expected are present and correct

## Configuration

Application and service running application are separated in two configuration file.

The service running application is configurable using the flexisipCCMP-gunicorn.conf.py file. You can see how to modify it on this link: https://docs.gunicorn.org/en/latest/settings.html#settings

The application is configurable using the flexisipCCMP.conf file:
- **flexisipCCMP**
  - *auth_type*: Type of authentication for user requests - possible values: `false` (no auth), `digest`, `keycloak`
  - *log_path*: Path where to store the logs (e.g. `/var/opt/belledonne-communications/log/flexisip-ccmp`)
  - *log_level*: Log level of the server, except for linphone SDK log - Possible values: `CRITICAL`, `ERROR`, `WARNING`, `INFO`, `DEBUG`
  - *sdk_log_level*: Log level of linphone SDK only - Possible values : `CRITICAL`, `ERROR`, `WARNING`, `INFO`, `DEBUG`
  - *use_json_endpoints*: Add or not JSON endpoints to the server - possible values: `true`, `false`
  - *use_xml_endpoints*: Add or not CCMP XML endpoints to the server - possible values: `true`, `false`
- **conferenceServer**
  - *lime_server_url*: URL of the lime server (e.g. `https://lime.example.com`)
  - *conference_focus_user*: Username of the conference focus that the user will use to call the conference (e.g. `conference-focus`)
  - *conference_focus_server_domain*: Domain of the server (e.g. `sip.example.com`)
  - *use_local_conference_database*: Use the local database or the remote database - Possible value: `true`, `false`
  - *local_database_path*: Path to the local database to use (not needed if `use_local_conference_database = false`)
  - *conference_database*: Credentials to connect to the remove database that will store the created conference (should be the same as the conference focus) (not needed if `use_local_conference_database = true`)
- **digest** (not needed if auth_type!=digest)
  - *realm_name*: Realm name
  - *available_algorithms*: Algorithms available (e.g. `MD5,SHA-256`)
  - *bdd_db*: Name of the bdd db
  - *bdd_host*: (Optional) Host of the bdd db
  - *bdd_port*:(Optional) Port of the bdd db
  - *bdd_user*: Username of the bdd user
  - *bdd_password*: Password of the bdd user
  - *bdd_password_request*: SQL request to retrieve the passwords for a user to check auth. (e.g. `"select password, algorithm from passwords where account_id=(select id from accounts where username= '{username}' and domain= '{domain}')"`)

    Each keywords surrounded with '{' '}' characters will be replaced by strings extracted from the HTTP request to authenticate.
    Only these keywords are mandatory:
      - *{username}*: the authorization username
      - *{domain}*: the authorization realm

    The request MUST returns a two-columns table, which columns are defined as follow:
    - 1st column: hashed password of the user or plain password if the associated algorithm.
    - 2nd column: the algorithm used to hash the associated password.
  - *max_nonce_usage*: (Optional) Maximum usage of a same nonce (default: no limit) 

- **keycloak** (not needed if auth_type!=keycloak)
  - *server_url*: URL of the keycloak server (e.g. `https://sso.example.com/`)
  - *client_id*: Client ID to use with the keycloak server
  - *realm_name*: Realm name to use with the keycloak server
  - *update_certs_time*: Delay between two certs refresh time (in minutes)
  - *update_certs_error_time*: Delay between two certs refresh time when previous refresh has failed (in minutes)
  - *sip_id_clim*: Name of the field to use to find the sip_identity in a token (e.g. `sip_identity`)
  - *audience*: Expected audience to find in the audience token field

## Actual implementation

### Launch the program

To run the program, you can use this command line in the root directory of this project (need **uvicorn** installed on your environment):

```bash
uvicorn flexisipccmp.main:app
```

/!\ `--reload` option does not work with the project

**Note**: Use `gunicorn` and `uvicorn-worker` for deployments

### Authentication

The authentication use keycloak to allow user to access the API (You can also disable authentication in conf).

You need to add a keycloak token it the *Authorization* Header like this : `Authorization:Bearer {token}`.
Do not forget to check your token validity and update it when needed!

**Note:** The authentication is used to allow the user to access the API and check that the user's sip URI correspond to the userID given in the requests.

### Do some requests

Get the URL indicated by the `uvicorn` command line (ex: *http://127.0.0.1:8000*) (we will use it as **uvicornServerURL** further in this document)

You can request the server using two format:

- XML (implementing the CCMP)
- JSON

We recommend you to use XML requests (reasons are explained in online server documentation)

Note: The request's response format is the same as the request format.

#### CCMP Request

Do a HTTP POST request at `<uvicornServerURL>/xml/`. This is the only endpoint and HTTP method to use for those type of request. The server understands the type of request using the body of the request.
The request body should have an XML representation that is conform to the [XCON CCMP schema](xcon-ccmp.xsd).

#### JSON Request

Do a HTTP request at `<uvicornServerURL>/json/...`. The endpoint and HTTP method to use change following the request you want to do :

- The endpoint corresponds to the operation you want to do (on a conference, on the user of a conference, ...)
- The HTTP method correspond to the ccmp operation equivalent: GET for retrieve, PUT for create, PATCH for update, DELETE for delete. If no operation is expected, use the GET HTTP method.

The request body should be a JSON representation that is conform to the documentation of the server.

### How does it works ?

We can divide flexisip ccmp in two main parts:

- An API based on Fastapi that will convert conference's request to actions to do on a linphone SDK
- A linphone core based on linphone SDK that will create conference scheduler to interact with an external database to modify conferences

We will explain how this first part is working. To know how the second part is working, refer to [Linphone SDK project](https://gitlab.linphone.org/BC/public/linphone-sdk).

#### Starting

When the server is starting, it will create:

- A linphone core based on the linphone factory
- An authenticate checker that will regularly update its information to be able to process authenticate part for a request
- Endpoints to interact with the API

#### Ready status

Except regularly tasks of the authenticate checker and linphone core, the server is waiting for request

Two types of request are possible: xml request (implementing the ccmp) and json request. In both case, the server will check authenticate and the presence of the parameters corresponding to the endpoint definition. For XML request, the server will also check this scheme, understand what type of request is expected and convert it into a simplified object. For JSON request, we are waiting directly a representation of those simplified objects.

Once in possession of those items, the process is exactly the same for all request (they call the same functions). A new step of check is done. First, the server will verify that the content of the object is correct, independently of the actual data in linphone (ex: does dates are correct, text fields have the correct format, ...). If the content is correct, the server will check that the operation feasibility in accordance to linphone data (does the conference exist for an update, check rights to do an action, ...).

This check validation passed, the server will do the operation by creating a conference scheduler and call the correct functionality of it. If a return is expected, we will first create an object that will be returned as a representation in case of a JSON request, or converted to and XML element is case of an XML request.

#### Ending

When the server is ending (manual action or due to a crash), it will destroy all elements that was created in the starting time and stop itself

### Functionalities

#### Available functionalities

- confsRequest
- confRequest
  - create 
  - retrieve
  - delete 
  - update 
- usersRequest
  - retrieve 
  - update
- userRequest
  - create
  - retrieve 
  - update 
  - delete
- options (only for XML)

#### In development functionalities


#### Unavailable functionalities

- blueprintsRequest
- blueprintRequest
  - create
  - retrieve
  - update
  - delete
- sidebarsByVal
- sidebarsByRef
- sidebarByVal
  - create
  - retrieve
  - update
  - delete
- sidebarByRef
  - create
  - retrieve
  - update
  - delete
- options (only for JSON)

## Tests

### Linting

Linting is done by **ruff** (use `pip install ruff` or `pip3 install ruff`)

### Test application

First you need to install the following tools:
- **httpx** (use `pip install httpx` or `pip3 install httpx`) - BSD
- **pytest** (use `pip install pytest` or `pip3 install pytest`) - MIT
- **coverage** (use `pip install coverage` or `pip3 install coverage`) -  Apache Software License (Apache-2.0)
- **requests_mock** (use `pip install requests_mock` or `pip3 install requests_mock`) -  Apache Software License (Apache-2)
- **pytest-asyncio** (use `pip install pytest-asyncio` or `pip3 install pytest-asyncio`) - MIT

To run the tests, use the following command :
```bash
pytest
```

To have the coverage of our tests
```bash
coverage run -m pytest
coverage report -m
```

You can add the `--branch` option if you want branch coverage.

You can add the `-vv` option if you want more verbose explanations.

### XML Schema

XML request and response are checked using the following XSDs:
- [XCON CCMP Schema](xml_schema/xcon-ccmp.xsd) 
- [RFC4575](xml_schema/rfc4575.xsd)
- [RFC5261](xml_schema/rfc5261.xsd)
- [RFC6502](xml_schema/rfc6502.xsd)
