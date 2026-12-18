# Testing a Distribution

The OpenSearch and OpenSearch-Dashboards run Integration and Backward Compatibility tests at the distribution level. Along with this, OpenSearch also runs Smoke tests and Performance (benchmark) tests at the distribution level.
Just like build, the distribution testing framework also depends on manifest. In this case, a test manifest. See sample test manifests for [OpenSearch](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/3.11.0/opensearch-3.11.0-test.yml) and [OpenSearch-Dashboards](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/3.11.0/opensearch-dashboards-3.11.0-test.yml).

## Test Manifest

The test manifest consist of the details of running the tests at the distribution such as, docker image to run tests on (per platform and distribution), component details such as name, configuration and what kind of tests to run (`integ-test`, `bwc-test`, `smoke-test`), testing configuration such as with or without security as well as any additional configuration to be added other than default to the test cluster, etc. See the [schema](https://github.com/opensearch-project/opensearch-build/blob/main/src/manifests/test_manifest.py#L14-L38) for test manifest.

## Testing in local

The [test-workflow](https://github.com/opensearch-project/opensearch-build/tree/main/src/test_workflow) hosts the source code for distribution test framework. 

```
./test.sh integ-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar
```

Additional arguments:

| name                   | description                                                             |
|------------------------|-------------------------------------------------------------------------|
| test-type              | Run tests of a test suite. [integ-test, bwc-test, smoke-test, perf-test, benchmark-test] |
| test-manifest-path     | Specify a test manifest path.                                           |
| --paths                | Specify paths for OpenSearch and OpenSearch Dashboards.                                                |
| --test-run-id          | Unique identifier for a test run.                                       |
| --base-path            | Base path for the integration test logs.                                |
| --ci-group             | Run a single CI group of a component's tests.                           |
| --component [name ...] | Test a subset of specific components.                                   |
| --keep                 | Do not delete the temporary working directory on both success or error. |
| -v, --verbose          | Show more verbose output.                                               |

### Integration Tests
In order to run the tests in your local, you can avoid installing the packages with right version by using a docker image. Each test manifest consist of the docker image to run tests on. Check the `ci` section of the [test manifest](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/3.11.0/opensearch-3.11.0-test.yml) to retrieve the docker images.

```
  docker run -u root -it opensearchstaging/ci-runner:ci-runner-almalinux8-opensearch-build-v1 /bin/bash
```

The CI images are also available on [Amazon ECR Public](https://gallery.ecr.aws/opensearchstaging/ci-runner), e.g. `public.ecr.aws/opensearchstaging/ci-runner:ci-runner-almalinux8-opensearch-build-v1`.

Set up the right JAVA_HOME version (check test manifest to see what version is being used to test the distribution) or node version as per the distribution version and clone this repository to start using testing framework.


To run integration tests locally, use below command. This pulls down the built bundle and its manifest file, reads all components of the distribution, and runs integration tests against each component.
 
Usage:

```bash
./test.sh integ-test <test-manifest-path> <target>
```

For example, to build the distribution locally and run integration test on locally built distribution:

```bash
./build.sh manifests/3.11.0/opensearch-3.11.0.yml
./assemble.sh tar/builds/opensearch/manifest.yml
./test.sh integ-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=tar # looks for "./tar/builds/opensearch/manifest.yml" and "./tar/dist/opensearch/manifest.yml"
```

Or run integration tests against an existing build:

```bash
./test.sh integ-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar # looks for https://.../builds/opensearch/manifest.yml and https://.../dist/opensearch/manifest.yml
```

To run OpenSearch Dashboards integration tests.

```bash
./test.sh integ-test manifests/3.11.0/opensearch-dashboards-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar opensearch-dashboards=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/3.11.0/latest/linux/x64/tar
```

To run OpenSearch Dashboards integration tests with local artifacts on different distributions
```bash
./test.sh integ-test manifests/3.11.0/opensearch-dashboards-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar opensearch-dashboards=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/3.11.0/latest/linux/x64/tar
./test.sh integ-test manifests/3.11.0/opensearch-dashboards-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/rpm opensearch-dashboards=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/3.11.0/latest/linux/x64/rpm
```

:warning: RPM Test requires user to run the `./test.sh` command with sudo permission, as rpm requires root to install and start the service.


### Backwards Compatibility Tests

The BWC tests running on distribution level are using the same framework from OpenSearch. The test cluster is spin up with the `latest` distribution bundle of provided version exclusively when the project is initialized with property `-PcustomDistributionDownloadType=bundle`. In this repo, the test workflow will be enable this gradle property by default. See [BWC test script](https://github.com/opensearch-project/opensearch-build/blob/edffab782abf96390b3993ccc92425c63ab77884/scripts/default/bwctest.sh#L38)

Example distribution bundle URL: `https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/1.3.2/latest/linux/x64/tar/dist/opensearch/opensearch-1.3.2-linux-x64.tar.gz`
This feature for BWC testing is supported for distribution versions starting `v1.3.2`.

On CI level for plugins, security certificates need to be manually imported when spinning up the test cluster as security plugin is included in the distribution bundle. When upgrading the version within the test cluster, `nextNodeToNextVersion` is used for a single node upgrade and `goToNextVersion` is for a full restart upgrade.

See [anomaly-detection#766](https://github.com/opensearch-project/anomaly-detection/pull/766) or [observability#1366](https://github.com/opensearch-project/observability/pull/1366) for more information.

Runs backward compatibility invoking `run_bwc_test.py` in each component from a distribution manifest.

Usage:

```bash
./test.sh bwc-test <test-manifest-path> <target>
```

For example, build locally and run BWC tests.

```bash
./build.sh manifests/3.11.0/opensearch-3.11.0.yml
./assemble.sh tar/builds/opensearch/manifest.yml
./test.sh bwc-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=tar # looks for "./tar/builds/opensearch/manifest.yml" and "./tar/dist/opensearch/manifest.yml"
```

Or run BWC tests against an existing build.

```bash
./test.sh bwc-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar # looks for https://.../builds/opensearch/manifest.yml and https://.../dist/opensearch/manifest.yml
```

To run OpenSearch Dashboards BWC tests.

```bash
./test.sh bwc-test manifests/3.11.0/opensearch-dashboards-3.11.0-test.yml --paths opensearch-dashboards=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/3.11.0/latest/linux/x64/tar
```

### Smoke Tests

The smoke tests verify that the core OpenSearch APIs and the plugin-specific APIs work as expected once everything is bundled into a distribution, before it is released. They start the distribution once, with security enabled, and send the API requests defined for each component to it. Smoke tests currently support OpenSearch and its plugins, not OpenSearch Dashboards.

#### Dependency on the OpenSearch API Specification

Each response is validated against the [OpenSearch API Specification](https://github.com/opensearch-project/opensearch-api-specification), the OpenAPI definition of the OpenSearch REST APIs:

* At the start of a run, the framework downloads the latest published specification from `https://api-spec.opensearch.org/opensearch-openapi.yaml`. If it cannot be downloaded, it falls back to the copy checked in at [smoke_tests_spec/opensearch-openapi-local.yaml](https://github.com/opensearch-project/opensearch-build/blob/main/src/test_workflow/smoke_test/smoke_tests_spec/opensearch-openapi-local.yaml), which is older and may not include recently added APIs.
* For every request, the response is validated with [openapi-core](https://github.com/python-openapi/openapi-core) against the operation in the specification that matches the API path and HTTP method. A test passes when the response matches the specification for that operation; a connection error or any validation error marks it as failed.
* As a result, an API can only be smoke tested if it is already defined in the OpenSearch API Specification. An API that is missing from the specification, or whose response does not match its schema, fails the smoke test even if it works correctly. Fixing such a failure means updating the specification, not the smoke test.

Before adding an API to the smoke tests, make sure it is onboarded to the OpenSearch API Specification repository. See the [OpenSearch API Specification Developer Guide](https://github.com/opensearch-project/opensearch-api-specification/blob/main/DEVELOPER_GUIDE.md) for how to add or update an API definition.

#### Onboarding a component

To add smoke tests for a component, follow the smoke testing steps in [Onboard to Test Workflow](https://github.com/opensearch-project/opensearch-build/blob/main/ONBOARDING.md#onboard-to-test-workflow).

#### Running smoke tests

Usage:

```bash
./test.sh smoke-test <test-manifest-path> --paths opensearch=<path-or-url>
```

For example, run smoke tests against an existing build:

```bash
./test.sh smoke-test manifests/3.11.0/opensearch-3.11.0-test.yml --paths opensearch=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/x64/tar
```

The stdout and stderr of every API request, including the response body and any validation error, are recorded per component and API in the test results, so a failure can be traced to the exact request and the part of the response that did not match the specification.

### Performance Tests

Runs benchmarking tests on a remote opensource OpenSearch cluster, uses [OpenSearch Benchmark](https://github.com/opensearch-project/OpenSearch-Benchmark).
At a high-level the benchmarking test workflow uses [opensearch-cluster-cdk](https://github.com/opensearch-project/opensearch-cluster-cdk.git) to first set-up an OpenSearch cluster (single/multi-node) and then executes `opensearch-benchmark` to run benchmark test against that cluster. The performance metric that opensearch-benchmark generates during the run are ingested into another OS cluster for further analysis and dashboarding purpose.

The benchmarking tests will be run nightly and if you have a feature in any released/un-released OpenSearch version that you want to benchmark periodically please create an issue and the team will reach out to you. In case you want to run the benchmarking test locally you can use `opensearch-cluster-cdk` repo to spin up an OS cluster in your personal AWS account and then use `opensearch-benchmark` to run performance test against it. The detailed instructions are available on respective GitHub repositories.

#### Onboard feature for nightly benchmark runs:

1. Checkout [opensearch-build](https://github.com/opensearch-project/opensearch-build) repo and open the Jenkinsfile for the type of benchmark:
   * `jenkins/opensearch/benchmark-test.jenkinsfile` for general OpenSearch benchmarks.
   * `jenkins/opensearch/benchmark-test-vectorsearch.jenkinsfile` for vector search (k-NN / neural search) benchmarks.
   * `jenkins/opensearch/benchmark-test-datafusion.jenkinsfile` for DataFusion benchmarks.
2. You will then need add an entry in the `parameterizedCron` section of the jenkinsfile. The entries are split across more than one string block because of Jenkins' string size limit; add yours to the last block.
3. The structure of a `parameterizedCron` entry is as follows:
   1. Schedule: `H <HOUR> * * *`, edit the `HOUR` section to any hour of the day, 0-23. `H` adds a jitter to the cron to make sure multiple crons are not started together.
   2. The artifact to test, given one of two ways:
      * BUNDLE_MANIFEST_URL: The distribution manifest URL that contains the artifact details such as tar location, arch, build id, commit-id, etc.
      * DISTRIBUTION_URL and DISTRIBUTION_VERSION: A publicly available tarball URL (for example a released artifact on artifacts.opensearch.org) and its version.
   3. TEST_WORKLOAD: This could be any workload that [opensearch-benchmark-workloads](https://github.com/opensearch-project/opensearch-benchmark-workloads) repo provides, if not provided `nyc_taxis` is used as default. Most nightly runs use `big5` or `http_logs`.
   4. SINGLE_NODE_CLUSTER: Values are `true/false`. Do you want to run the benchmark against a single-node cluster or multi-node. For multi-node, set DATA_NODE_COUNT (and other node counts) as needed.
   5. MIN_DISTRIBUTION: Values are `true/false`. If the artifact you provided is a min/snapshot distribution then set this as `true` else don't provide this parameter.
   6. SECURITY_DISABLED: Set to `true` to force-disable security on the cluster. By default security is enabled when the distribution includes the security plugin.
   7. ADDITIONAL_CONFIG: The configuration that needs to be added to `opensearch.yml` to enable your feature.
   8. USER_TAGS: The metadata that needs to be added to the benchmark metrics ingested in datastore, this helps filter out the metrics for each use-case. Mandatory tags are `run-type:nightly,segrep:<disabled|enabled>,arch:<arm64|x64>,instance-type:<instance-type>,major-version:<3x|2x>,cluster-config:<arch>-<instance-type>-<string that will help identify the feature>`. Pull request benchmarks find their baseline by the `cluster-config` tag of the baseline entries in `benchmark-pull-request.jenkinsfile`.
   9. WORKLOAD_PARAMS: Additional parameters that need to be passed to opensearch-benchmark workload.
   10. TEST_PROCEDURE, INCLUDE_TASKS / EXCLUDE_TASKS, CAPTURE_NODE_STAT and TELEMETRY_PARAMS: Optional opensearch-benchmark options to select the test procedure and tasks and to capture node stats.
   11. To get more information on each parameter and explore more options, see the `parameters` section of the [jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-test.jenkinsfile).

Here's a sample entry that runs the `http_logs` workload nightly against a 3-data-node arm64 cluster with segment replication:
```
H 8 * * * %BUNDLE_MANIFEST_URL=https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/3.11.0/latest/linux/arm64/tar/dist/opensearch/manifest.yml;TEST_WORKLOAD=http_logs;SINGLE_NODE_CLUSTER=false;DATA_NODE_COUNT=3;USER_TAGS=run-type:nightly,segrep:enabled,arch:arm64,instance-type:r6g.xlarge,major-version:3x,cluster-config:arm64-r6g.xlarge-3-data-3-shards-0-replica;ADDITIONAL_CONFIG=cluster.indices.replication.strategy:SEGMENT;WORKLOAD_PARAMS={"number_of_replicas":"0","number_of_shards":"3"};EXCLUDE_TASKS=type:search,force-merge-1-seg,refresh-after-force-merge-1-seg
```

Once you have added the configuration in the jenkinsfile please raise the PR and team will review it.   

## Testing in CI/CD

The `build` workflow automates the process to generate all OpenSearch and OpenSearch Dashboards artifacts, and provide them as distributions to the `test` workflow, which runs exhaustive testing on the artifacts based on the artifact type. The next section talks in detail about the test workflow. See the details below for each type of tests run at the distribution level. All the distribution level test workflows (integ tests, BWC tests and perfomance tests) are run on jenkins.

### Integration tests

__Note: [OpenSearch CI/CD system](https://build.ci.opensearch.org/) now requires authentication for readOnly access as well. Please proceed to login using your GitHub account.__

The integration tests for OpenSearch are run via [integ-test](https://build.ci.opensearch.org/view/Test/job/integ-test/) job and for OpenSearch-Dashboards via [integ-test-opensearch-dashboards](https://build.ci.opensearch.org/view/Test/job/integ-test-opensearch-dashboards/) job. These jobs are mainly triggered via distribution build jobs after a distribution is created successfully. They are also triggered manually when required such as during releases or via cronjobs.
The job reads the build artifact composition from the associated manifest files and spins up parallel, independent integrationTest runs for each component built inside the artifact. For instance, if the artifact is a full distribution, which has all OpenSearch plugins, the job will kick off integration test suite for each individual plugin. Each plugin is run on an independent cluster and in independent container. After the test runs are complete, a test-report is generated using [report-workflow](https://github.com/opensearch-project/opensearch-build/tree/main/src/report_workflow). 


After every integration test run, the [integ-test-notification](https://build.ci.opensearch.org/job/integ-test-notification/) job reads the results indexed on the metrics cluster and creates, updates or closes an `[AUTOCUT] Integration Test Failed for <component>-<version>` issue in each component's repository. The integ test jobs also validate the artifacts with [distribution-validation](https://build.ci.opensearch.org/job/distribution-validation/) before running the tests to make sure the cluster runs normally.

### Smoke tests

The smoke tests for OpenSearch are run via the [smoke-test](https://build.ci.opensearch.org/job/smoke-test/) job. Like the integration tests, it is triggered by the OpenSearch distribution build job (`SMOKE_TEST_JOB_NAME`) for each Linux platform and distribution in `TEST_PLATFORM` and `TEST_DISTRIBUTION`, and can also be run manually with a `TEST_MANIFEST` and `BUILD_MANIFEST_URL`. The results are indexed into the `opensearch-smoke-test-results` index on the metrics cluster.

### Backward Compatibility tests

The BWC tests for OpenSearch are run via [bwc-test](https://build.ci.opensearch.org/view/Test/job/bwc-test/) job and for OpenSearch-Dashboards via [bwc-test-opensearch-dashboards](https://build.ci.opensearch.org/view/Test/job/bwc-test-opensearch-dashboards/) job. These jobs that runs bwc tests on the current version and compatible bwc versions of the artifact. The core engines and respective plugins would have their backwards compatibility tests and a `bwctest.sh` which will be used to trigger the bwc tests.

### Performance test

The Performance tests for OpenSearch are run using [benchmark-test](https://build.ci.opensearch.org/view/Test/job/benchmark-test/) job. This job is triggered via cronjob for recently released and upcoming release versions of OpenSearch. See the jenkins file configuration [here](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-test.jenkinsfile). Separate jobs run the vector search and DataFusion nightly benchmarks, benchmark pull requests against the nightly baseline, and run workloads against existing cluster endpoints; see the [Benchmark Group](OpenSearch-Project-Build-System-Quick-Overview#213-benchmark-group) for the full list.
