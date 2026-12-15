# OpenSearch and OpenSearch Dashboards 2.19.9 Release Notes

## Release Details
[OpenSearch 2.19.9](https://opensearch.org/artifacts/by-version/#release-2-19-9) includes the following bug fix and maintenance updates.

OpenSearch [Release Notes](https://github.com/opensearch-project/OpenSearch/blob/2.19/release-notes/opensearch.release-notes-2.19.9.md).

OpenSearch Dashboards [Release Notes](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/2.19/release-notes/opensearch-dashboards.release-notes-2.19.9.md).

## BUG FIXES

### OpenSearch Alerting

* Register findings indices as protected system indices to prevent direct access when the security plugin is enabled ([#2310](https://github.com/opensearch-project/alerting/pull/2310))

### OpenSearch Flow Framework

* Fix parse failures in SDK client callbacks to report errors through the listener instead of hanging the request ([#1541](https://github.com/opensearch-project/flow-framework/pull/1541))

### OpenSearch ML Commons

* Restore caller context after model group name lookup in Register Model, fixing access control bypass when no model\_group\_id is provided ([#5366](https://github.com/opensearch-project/ml-commons/pull/5366))
* Validate access control fields on Update Connector to prevent unauthorized access mode and backend role changes ([#5367](https://github.com/opensearch-project/ml-commons/pull/5367))

### OpenSearch Learning To Rank Base

* Disable Mustache partial template resolution in CustomMustacheFactory ([#387](https://github.com/opensearch-project/opensearch-learning-to-rank-base/pull/387))

### OpenSearch Remote Metadata Sdk

* Preserve explicit null values in remote cluster update and bulk update documents by serializing with XContent instead of the Jackson mapper ([#504](https://github.com/opensearch-project/opensearch-remote-metadata-sdk/pull/504))
* Use a consistent read for the DynamoDB update pre-read to prevent stale reads and NullPointerExceptions after recent puts ([#509](https://github.com/opensearch-project/opensearch-remote-metadata-sdk/pull/509))
* Reuse `buildGetItemRequest` in DynamoDB retry-update path and reject updates to items whose stored `_source` is not a map (e.g., encrypted items) ([#513](https://github.com/opensearch-project/opensearch-remote-metadata-sdk/pull/513))

### OpenSearch Security

* Fix null field name handling in DlsFlsFilterLeafReader.isMasked that caused HTTP 500 errors on `_geo_distance` sorts ([#6806](https://github.com/opensearch-project/security/pull/6806))
* Reject reserved internal identity prefixes in JWT subjects, impersonation, and user injection to prevent authentication bypass ([#6833](https://github.com/opensearch-project/security/pull/6833))
* Reject term and phrase suggestions on indices with document-level security, field-level security, or field masking to prevent information leakage ([#6865](https://github.com/opensearch-project/security/pull/6865))
* Fix compliance read history dropping `_routing` and other string stored fields ([#6867](https://github.com/opensearch-project/security/pull/6867))

### OpenSearch Security Dashboards Plugin

* Send only auth headers from the read-only tenant check to prevent TLS hostname failures and spurious failed-login counts ([#2587](https://github.com/opensearch-project/security-dashboards-plugin/pull/2587))

## INFRASTRUCTURE

### OpenSearch ML Commons

* Run PR CI without secrets and gate model integration tests on the merge queue ([#5374](https://github.com/opensearch-project/ml-commons/pull/5374))

### OpenSearch Learning To Rank Base

* Add integration test that restores feature stores onto a new cluster ([#455](https://github.com/opensearch-project/opensearch-learning-to-rank-base/pull/455))

### OpenSearch Security Dashboards Plugin

* Disable multi-tenancy in multi-data-source Cypress tests to fix credential lookup failures ([#2479](https://github.com/opensearch-project/security-dashboards-plugin/pull/2479))
* Backport `/osd` authentication and SAML IdP test fixes with Cypress 15 upgrade ([#2557](https://github.com/opensearch-project/security-dashboards-plugin/pull/2557))
* Fix OIDC CI on Java 25 by updating Keycloak fixture to 26.8.2 ([#2621](https://github.com/opensearch-project/security-dashboards-plugin/pull/2621))

### OpenSearch Skills

* Strip shaded Jetty from bundled spark-core to clear CVE flags ([#837](https://github.com/opensearch-project/skills/pull/837))

## MAINTENANCE

### OpenSearch Alerting Dashboards Plugin

* Remediate 5 CVEs by bumping decode-uri-component, moment, pbkdf2, and qs to patched versions ([#1556](https://github.com/opensearch-project/alerting-dashboards-plugin/pull/1556))
* Fix CVE-2026-137199, CVE-2026-137198, and CVE-2026-137197 by bumping cross-spawn from 7.0.6 to 7.1.2 ([#1557](https://github.com/opensearch-project/alerting-dashboards-plugin/pull/1557))

### OpenSearch Anomaly Detection

* Bump urllib3 from 2.7.0 to 2.8.0 to fix CVE-2026-97689, CVE-2026-97687, and CVE-2026-97688 ([#1824](https://github.com/opensearch-project/anomaly-detection/pull/1824))

### OpenSearch Anomaly Detection Dashboards Plugin

* Remediate CVEs by bumping decode-uri-component, moment, and pbkdf2 to patched versions ([#1276](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin/pull/1276))
* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 ([#1279](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin/pull/1279))

### OpenSearch Dashboards Notifications

* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 ([#512](https://github.com/opensearch-project/dashboards-notifications/pull/512))
* Bump qs from 6.15.3 to 6.17.1 to address CVE-2026-82562 and CVE-2026-82417 ([#514](https://github.com/opensearch-project/dashboards-notifications/pull/514))

### OpenSearch Dashboards Observability

* Bump cross-spawn to 7.1.2 to fix CVE-2026-137199 command injection vulnerability ([#3005](https://github.com/opensearch-project/dashboards-observability/pull/3005))
* Bump fast-uri to 3.1.8 to address CVE-2026-86472 ([#2997](https://github.com/opensearch-project/dashboards-observability/pull/2997))
* Replace react-graph-vis with a local VisGraph component to remove vulnerable plugin-level uuid dependency (CVE-2026-41907) ([#3006](https://github.com/opensearch-project/dashboards-observability/pull/3006))

### OpenSearch Dashboards Query Workbench

* Bump js-yaml to 3.15.2 to address CVE-2026-84375 ([#625](https://github.com/opensearch-project/dashboards-query-workbench/pull/625))
* Bump qs to 6.16.1 to address CVE-2026-110816 (medium-severity DoS via uncaught TypeError in `qs.stringify`) ([#616](https://github.com/opensearch-project/dashboards-query-workbench/pull/616))
* Bump cross-spawn to 7.1.2 to address CVE-2026-137197, CVE-2026-137198, and CVE-2026-137199 (Windows command/argument injection) ([#627](https://github.com/opensearch-project/dashboards-query-workbench/pull/627))

### OpenSearch Dashboards Reporting

* Remediate 7 CVEs by bumping browserslist, decode-uri-component, moment, pbkdf2, and qs to patched versions ([#840](https://github.com/opensearch-project/dashboards-reporting/pull/840))
* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 and CVE-2026-137198 ([#845](https://github.com/opensearch-project/dashboards-reporting/pull/845))
* Resolve uuid to 11.1.1 to fix CVE-2026-41907 ([#846](https://github.com/opensearch-project/dashboards-reporting/pull/846))

### OpenSearch Index Management Dashboards Plugin

* Remediate 9 CVEs by bumping brace-expansion, decode-uri-component, js-yaml, moment, pbkdf2, and qs to patched versions ([#1506](https://github.com/opensearch-project/index-management-dashboards-plugin/pull/1506))
* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 ([#1507](https://github.com/opensearch-project/index-management-dashboards-plugin/pull/1507))

### OpenSearch ML Commons

* Force all JLine modules to 3.30.15 to address CVE-2026-77420, CVE-2026-77421, and CVE-2026-77422 ([#5360](https://github.com/opensearch-project/ml-commons/pull/5360))

### OpenSearch ML Commons Dashboards

* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 ([#532](https://github.com/opensearch-project/ml-commons-dashboards/pull/532))

### OpenSearch Performance Analyzer

* Update dependency licenses for guava 33.8.0-jre ([#1003](https://github.com/opensearch-project/performance-analyzer/pull/1003))

### OpenSearch Query Insights Dashboards

* Remediate 3 CVEs by bumping `browserslist` to 4.28.7 and `pbkdf2` to 3.1.7 ([#641](https://github.com/opensearch-project/query-insights-dashboards/pull/641))
* Bump `cross-spawn` to 7.1.0 to address CVE-2026-137199 ([#642](https://github.com/opensearch-project/query-insights-dashboards/pull/642))

### OpenSearch Security

* Bump lz4-java from 1.11.1 to 1.11.4 to address CVE-2026-106450, CVE-2026-106451, CVE-2026-106452, and CVE-2026-106453 ([#6843](https://github.com/opensearch-project/security/pull/6843))
* Bump snappy-java from 1.1.10.7 to 1.1.10.12 to address CVE-2026-93451 and CVE-2026-108106 ([#6879](https://github.com/opensearch-project/security/pull/6879))
* Bump guava from 33.4.0-jre to 33.8.0-jre to address CVE-2026-102554 ([#6884](https://github.com/opensearch-project/security/pull/6884))

### OpenSearch Security Analytics Dashboards Plugin

* Remediate 6 CVEs by bumping browserslist, moment, pbkdf2, and qs to patched versions ([#1620](https://github.com/opensearch-project/security-analytics-dashboards-plugin/pull/1620))
* Bump uuid to 11.1.1 to address CVE-2026-41907 ([#1625](https://github.com/opensearch-project/security-analytics-dashboards-plugin/pull/1625))
* Bump cross-spawn from 7.0.6 to 7.1.2 to address CVE-2026-137199 ([#1623](https://github.com/opensearch-project/security-analytics-dashboards-plugin/pull/1623))

### OpenSearch Security Dashboards Plugin

* Remediate CVEs by bumping basic-ftp, node-forge, pbkdf2, and qs to patched versions ([#2616](https://github.com/opensearch-project/security-dashboards-plugin/pull/2616))
* Bump cross-spawn to 7.1.0 to address CVE-2026-137199 ([#2620](https://github.com/opensearch-project/security-dashboards-plugin/pull/2620))
* Bump qs to 6.16.2 and node-forge to 1.4.4 to resolve multiple moderate and low severity advisories ([#2617](https://github.com/opensearch-project/security-dashboards-plugin/pull/2617))