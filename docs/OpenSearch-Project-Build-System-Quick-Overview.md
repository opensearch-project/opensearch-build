## 1. Build System

The OpenSearch Project has implemented automated build system to manage the complete lifecycle of its public released products and their corresponding artifacts. This build system functions as a continuous integration and continuous deployment (CI/CD) system, initiating the generation of artifacts, and automatically executing tests for each build. Subsequently, automated promotion workflows ensure the shipment of final products to target public distribution channels for users to access, including Docker / ECR, Amazon Simple Storage Service (Amazon S3), Maven, and many more third party services.

The **infrastructure** of the build system is implemented using the AWS Cloud Development Kit (AWS CDK) and is entirely reproducible by the community, with its open-source code available in the [opensearch-ci](https://github.com/opensearch-project/opensearch-ci) repository. It uses Jenkins as the main automation tool to drive all the necessary workflows. As of now, it heavily relies on AWS Services to provision necessary resources, including EC2 instances, S3 Buckets, and CloudFront. Secrets used by the workflows are resolved at runtime from 1Password (`op://opensearch-release-secrets/...` references in the Jenkinsfiles and libraries).

The **automation scripts** of the build system are developed using Python, Groovy, and Shell. These scripts are responsible for executing actual workflows on the infrastructure created with CDK. The code is open-source and accessible to the public in the [opensearch-build](https://github.com/opensearch-project/opensearch-build) and [opensearch-build-libraries](https://github.com/opensearch-project/opensearch-build-libraries) repositories. Users have the flexibility to utilize the code for replicating workflows on their own infrastructure / server setups, or utilizing our pre-made Docker CI Images, available on [Docker Hub](https://hub.docker.com/r/opensearchstaging/ci-runner/tags?page=1&ordering=last_updated) and [Amazon ECR Public](https://gallery.ecr.aws/opensearchstaging/ci-runner). They can follow the requirements and tutorials outlined in the [README](https://github.com/opensearch-project/opensearch-build/blob/main/README.md) for easy on-boarding process. 

### 1.1 Jenkins Instances

The project currently runs two Jenkins instances. Both require logging in with your GitHub account, including for read-only access.

| Jenkins | Jobs |
|---|---|
| [build.ci.opensearch.org](https://build.ci.opensearch.org/) | All build, test, benchmark, docker and release workflows described on this page. |
| [jenkins.opensearch.org](https://jenkins.opensearch.org/) | `gradle-check`, `gradle-check-flaky-test-detector` and `manifest-update`. |

Jenkinsfiles named `*-lf.jenkinsfile` are the versions prepared for [jenkins.opensearch.org](https://jenkins.opensearch.org/). See the [Jenkins Job Catalog](Jenkins-Job-Catalog) for the source file of every job.


## 2. Release Type

In the OpenSearch Project, there are two types of releases: **Bundled Distribution Release** and **Standalone Component Release**. The former primarily focuses on the OpenSearch and OpenSearch-Dashboards products, bundling the core engine component with all related plugins into a all-in-one type of artifact. The latter involves standalone components such as [opensearch-java](https://github.com/opensearch-project/opensearch-java), [opensearch-js](https://github.com/opensearch-project/opensearch-js), and other related drivers, clients and libraries, which can be released independently without any other dependencies.

The **Bundled Distribution Release** primarily relies on the Jenkins for its various activities / tasks. Several jobs/workflows have been created for this type of release. At a high level, we can categorize these workflows into multiple groups: **build**, **test**, **benchmark**, **gradle-check**, **promotion**, **release automation**, and others. Each of these groups uses different resources and code for different purposes.

The **Standalone Component Release**, on the other hand, primarily utilizes GitHub Actions. It either directly builds and releases from GitHub Runner or calls a GitHub Webhook to initiate a workflow on Jenkins to accomplish the task.


### **2.1 Bundled Distribution Release**

#### **2.1.1 Build Group**

This group consists of workflows that clone, build, assemble, and store OpenSearch/OpenSearch-Dashboards and its related plugin artifacts in one take.

__Note: Both Jenkins instances require authentication for read-only access as well. Please log in using your GitHub account. See [Jenkins Instances](#11-jenkins-instances) for which jobs run where.__

##### **2.1.1.1 Check-for-build**
The "[check-for-build](https://build.ci.opensearch.org/job/check-for-build/)" workflow periodically checks for new changes in the opensearch-project repositories. It runs on a `parameterizedCron`, with one entry per input manifest; the default is once a day (`H 1 * * *`), and the frequency is increased while a release is in progress (see [Releasing the Distribution](Releasing-the-Distribution#increase-the-build-frequency)). It generates a stable (locked) version of the input manifest and compares it with the one stored for the last build on the staging S3 bucket. If they differ, it triggers the build workflows "[distribution-build-opensearch](https://build.ci.opensearch.org/job/distribution-build-opensearch/)" and "[distribution-build-opensearch-dashboards](https://build.ci.opensearch.org/job/distribution-build-opensearch-dashboards/)". An internal lock per manifest and target job prevents duplicate builds from queuing up.

##### **2.1.1.2 Distribution-build-opensearch / Distribution-build-opensearch-dashboards**
These two workflows start by cloning the repository of each component (including core engine and related plugins), compiling the source code, and storing temporary individual artifacts for future use. The builds run in parallel stages per platform, architecture and distribution: Linux x64/arm64 TAR, RPM and DEB, and Windows x64 ZIP. After the completion of all builds, the assemble process follows, installing all presented plugin artifacts on top of the core artifact, and archiving the final result into the corresponding final bundled distribution artifact, such as TAR, DEB/RPM, or ZIP. Subsequently, these final artifacts are permanently stored in the staging S3 bucket, allowing later access through CloudFront URLs linked with Route53 DNS.

A few behaviours worth knowing:
* **Parallel component builds**: OpenSearch components are built in parallel, following their dependency graph (`PARALLEL`, 4 workers by default).
* **Incremental builds**: when `INCREMENTAL` is enabled (the default), only components whose commit changed since the previous build (`PREVIOUS_BUILD_ID`, defaults to `latest`), plus the plugins that depend on them, are rebuilt; the rest are reused from that build.
* **Build results**: every component's pass/fail result is indexed into the `opensearch-distribution-build-results` index on the [metrics cluster](https://metrics.opensearch.org). These results drive the `AUTOCUT` build failure issues used to notify the component owners .(See [Releasing the Distribution](Releasing-the-Distribution#autocut-issues)).
* **Min snapshots**: OpenSearch builds also trigger "[publish-opensearch-min-snapshots](https://build.ci.opensearch.org/job/publish-opensearch-min-snapshots/)" responsible for building just the core engine. It publishes `opensearch-min` snapshots for Linux x64/arm64, macOS arm64 and Windows x64 to `artifacts.opensearch.org/snapshots/core/opensearch/`.

##### **2.1.1.3 Docker-build and Docker-scan**
As for Docker bundled distribution, an additional workflow named "[docker-build](https://build.ci.opensearch.org/job/docker-build/)" comes into play. This workflow specifically utilizes the TAR distribution bundled artifacts to generate Docker Images. Once both the Linux x64 and arm64 TAR artifacts are built, the "[distribution-build-opensearch](https://build.ci.opensearch.org/job/distribution-build-opensearch/)" and "[distribution-build-opensearch-dashboards](https://build.ci.opensearch.org/job/distribution-build-opensearch-dashboards/)" workflows trigger the "[docker-build](https://build.ci.opensearch.org/job/docker-build/)" workflow. It downloads both TAR artifacts, builds multi-arch images on an Amazon Linux 2023 base image (Amazon Linux 2 for 1.x versions) with the docker buildx toolset, and pushes them to the [opensearchstaging](https://hub.docker.com/u/opensearchstaging) DockerHub registry and to [public.ecr.aws/opensearchstaging](https://gallery.ecr.aws/opensearchstaging/) ECR registery with the `<version>` tag. Every docker build is followed by "[docker-scan](https://build.ci.opensearch.org/job/docker-scan/)", a workflow to run security scanning for possible vulnerabilities with the Trivy tool. The results of the scan are then reported back in both TXT and JSON format.

Released docker images are also refreshed every month (on the 15th) by the "[docker-re-release](https://build.ci.opensearch.org/job/docker-re-release/)" workflow, which rebuilds the latest 2.x and 3.x production images on top of updated base images and promotes them again.

![2-1-1-flow](images/2-1-1-flow.png)


#### **2.1.2 Test Group**

This group consists of workflows that run backward-compatibility test (bwcTest), integration test (integTest) and smoke test for the OpenSearch and OpenSearch-Dashboards related plugin artifacts in parallel stages, and the workflows that validate the distribution artifacts.

##### **2.1.2.1 Backward-compatibility test(s)**
The "[bwc-test](https://build.ci.opensearch.org/job/bwc-test/)" and the "[bwc-test-opensearch-dashboards](https://build.ci.opensearch.org/job/bwc-test-opensearch-dashboards/)" workflows are designed to perform backward-compatibility tests for each new release. We follow SemVar guidelines to make sure that minor / patch releases do not introduce backward incompatible changes. We perform two types of bwctests on our build system, based on the setups and test cases of each individual component repository:


* Rolling Restart Upgrade Test:
    * Cluster with 3 nodes on version 1.x 
    * Upgrade 1 node at a time from 1.x to 2.x 
    * Possibility of nodes having mixed versions in the process of the upgrade test
    * Run test against the cluster 

* Full Restart Upgrade Test: 
    * Cluster with 3 nodes on version 1.x 
    * Upgrade all 3 node simultaneously from 1.x to 2.x 
    * Ensure no mixed versions on the nodes
    * Perform tests against the cluster

##### **2.1.2.2 Integ-test**
The "[integ-test](https://build.ci.opensearch.org/job/integ-test/)" and the "[integ-test-opensearch-dashboards](https://build.ci.opensearch.org/job/integ-test-opensearch-dashboards/)" workflows are designed to execute component / plugin specific integration tests for OpenSearch and OpenSearch-Dashboards respectively. For OpenSearch plugins, the "[integ-test](https://build.ci.opensearch.org/job/integ-test/)" workflow initially retrieves the relevant bundled distribution artifacts built with the  "[distribution-build-opensearch](https://build.ci.opensearch.org/job/distribution-build-opensearch/)", workflows from the staging S3 bucket. It will then deploy an OpenSearch cluster with the artifacts on the build system agents with docker container through EC2 instances, serving as the test cluster. Subsequently, it clones all plugin repositories using Git and concurrently executes the `integTest` task defined in the `build.gradle` config file through `Gradle` build tool. The results and logs of the tests are gathered and stored back in the staging S3 bucket for future use.

For OpenSearch-Dashboards plugins, the "[integ-test-opensearch-dashboards](https://build.ci.opensearch.org/job/integ-test-opensearch-dashboards/)" workflow similarly retrieves the bundled distribution artifacts and uploads test results to the staging S3 bucket. The difference is that OpenSearch-Dashboards integTest clones the "[opensearch-dashboards-functional-test](https://github.com/opensearch-project/opensearch-dashboards-functional-test) (functional-test repo)" repository instead of individual plugin repository. The OpenSearch-Dashboards plugins utilize `Cypress` as the front-end test framework.

##### **2.1.2.3 Smoke-test**
The "[smoke-test](https://build.ci.opensearch.org/job/smoke-test/)" workflow verifies the basic functionality of an OpenSearch distribution bundle with all plugins installed. It deploys the distribution once and runs a set of API calls per plugin, defined in the [smoke test specs](https://github.com/opensearch-project/opensearch-build/tree/main/src/test_workflow/smoke_test/smoke_tests_spec). Results are indexed into the `opensearch-smoke-test-results` index on the metrics cluster.

![2-1-2-flow](images/2-1-2-flow.png)


#### **2.1.3 Benchmark Group**

This group consists of the workflows that run Performance Benchmark tests for OpenSearch Core and its plugins, utilizing [opensearch-benchmark](https://github.com/opensearch-project/opensearch-benchmark) (a macro-benchmarking framework).

##### **2.1.3.1 Benchmark-test**
The "[benchmark-test](https://build.ci.opensearch.org/job/benchmark-test/)" workflow involves two main actions. Firstly, it clones the [opensearch-cluster-cdk](https://github.com/opensearch-project/opensearch-cluster-cdk) repository and sets up EC2 instances / servers using the provided user parameters. Once this setup is complete, it downloads a tarball artifact with the specified version onto the provisioned EC2 instance and deploys it as a complete OpenSearch cluster.

Once the cluster is up online and in a green state, the workflow utilizes the `opensearch-benchmark` tool on the Jenkins Agent (container). This tool then downloads benchmark workload files and initiates the sending of workloads to the cluster. The tool monitors the cluster's responses to these calls, and collects data on index and query performance/latency.

A comprehensive report is generated and stored for later analysis. Once completed, the data is made available on the [benchmarks page](https://opensearch.org/benchmarks) of the official [opensearch.org](http://opensearch.org/) website for the community to review and check.

The cluster to test can be given either as a distribution manifest (`BUNDLE_MANIFEST_URL`) or as a tarball URL plus its version (`DISTRIBUTION_URL` and `DISTRIBUTION_VERSION`). Nightly runs are configured as `parameterizedCron` entries in the Jenkinsfile (see [Testing the Distribution](Testing-the-Distribution#onboard-feature-for-nightly-benchmark-runs)).

![2-1-3-benchmark-page](images/2-1-3-benchmark-page.png)
![2-1-3-flow](images/2-1-3-flow.png)

#### **2.1.4 Gradle-Check Group**

This group consists of the workflow that run Gradle-Check for the [OpenSearch Core](https://github.com/opensearch-project/OpenSearch) repository. These workflows run on [jenkins.opensearch.org](https://jenkins.opensearch.org/).

##### **2.1.4.2 Gradle-Check**
The "[gradle-check](https://jenkins.opensearch.org/job/gradle-check/)" workflow is utilized to run a set of unit tests, integration tests, and backward-compatibility tests associated with OpenSearch Core code. Due to the extensive amount of tests it consists, the workflow is quite resource-intensive and demands careful attention to ensure successful execution. Originally set up with GitHub Runner, the workflow was subsequently [migrated to Jenkins](https://github.com/opensearch-project/opensearch-build/issues/851) because the default GitHub runner configurations (2CPU/2GB RAM) could not meet its hardware requirements.

The Jenkinsfile and its trigger script now live in the OpenSearch Core repository, under [.ci/jenkins](https://github.com/opensearch-project/OpenSearch/tree/main/.ci/jenkins); the copy in this repository was moved to [jenkins/legacy/gradle](https://github.com/opensearch-project/opensearch-build/tree/main/jenkins/legacy/gradle) and is no longer used.

Initiated by a commit in a PR, the [gradle-check GitHub Action](https://github.com/opensearch-project/OpenSearch/blob/main/.github/workflows/gradle-check.yml) calls a generic webhook on [jenkins.opensearch.org](https://jenkins.opensearch.org/) to invoke the "[gradle-check](https://jenkins.opensearch.org/job/gradle-check/)" workflow along with relevant metadata, including the git repository and reference. The workflow runs on a single-executor Ubuntu 24.04 agent (M8a 8xlarge) and clones the OpenSearch Core repository using the specified git reference. A sequence of environment checks and setups is executed, including the verification of the installed JDKs, clearing existing Docker containers, and purging the Gradle cache. Following these preparations, the actual tests are initiated with `./gradlew check -Dtests.coverage=true` by default (`GRADLE_CHECK_COMMAND`), with a 2-hour timeout.

The aforementioned GitHub Action periodically checks the status of the "[gradle-check](https://jenkins.opensearch.org/job/gradle-check/)" workflow via the Jenkins API. Upon completion of the workflow on Jenkins, it provides the final result of the run as a comment on the associated PR so the contributors can act accordingly. The results have three outcomes: **FAILURE**, **UNSTABLE**, **SUCCESS**.

##### **2.1.4.3 Gradle-Check-Flaky-Test-Detector**
The "[gradle-check-flaky-test-detector](https://jenkins.opensearch.org/job/gradle-check-flaky-test-detector/)" workflow runs every 6 hours. It queries the gradle-check test results stored on the metrics cluster (`gradle-check` index) for test classes that failed in post-merge runs over the last 30 days, and creates or updates one GitHub issue per test class in the OpenSearch repository, listing the failing tests, the related pull requests and the gradle-check builds.

![2-1-4-flow](images/2-1-4-flow.png)



#### **2.1.5 Promotion Group**

This group consists of workflows that responsible for promoting and releasing production-grade artifacts, for OpenSearch and OpenSearch-Dashboards, across various distributions and corresponding release channels.

##### **2.1.5.2 Central-release-promotion**
The "[central-release-promotion](https://build.ci.opensearch.org/job/central-release-promotion/)" workflow is the single entry point for a release. Given the release version and the OpenSearch / OpenSearch-Dashboards RC build numbers (`PROJECTS` selects both or one of them), it runs the following stages in order:

1. **Validate staging artifacts**: runs "[distribution-validation](https://build.ci.opensearch.org/job/distribution-validation/)" on the RC's staging TAR, RPM, YUM, DEB, ZIP and Docker artifacts for x64 and arm64.
2. **Publish**: runs "[distribution-promote-repos](https://build.ci.opensearch.org/job/distribution-promote-repos/)" for the APT and YUM repositories, and "[distribution-promote-artifacts](https://build.ci.opensearch.org/job/distribution-promote-artifacts/)" for every platform, architecture and distribution, in parallel.
3. **Invalidate CloudFront and promote docker**: invalidates the `releases/bundle/<product>/<major>.x/*` paths and runs "[docker-promotion](https://build.ci.opensearch.org/job/docker-promotion/)" in parallel.
4. **Validate production artifacts**: runs "[distribution-validation](https://build.ci.opensearch.org/job/distribution-validation/)" again on the published production artifacts and images.
5. **Publish to Maven**: triggers "[publish-to-maven](https://build.ci.opensearch.org/job/publish-to-maven/)" for OpenSearch without waiting for it to finish.

##### **2.1.5.3 Distribution-promote-artifacts**
The "[distribution-promote-artifacts](https://build.ci.opensearch.org/job/distribution-promote-artifacts/)" workflow is used to publish Linux TAR, Linux DEB, Linux RPM, and Windows ZIP distribution. The workflow first retrieves the corresponding artifacts located on staging S3 bucket, and put to subfolders to organize accordingly. The artifacts will then get signed by creating a PGP detached signature, through AWS Lambda functions. A SHA512 checksum file will also get created for each artifacts, and saved for later use. After all of these actions, all the files will be will then be uploaded to production S3 bucket to be accessed by community through CloudFront URLs.

##### **2.1.5.4 Distribution-promote-repos**
The "[distribution-promote-repos](https://build.ci.opensearch.org/job/distribution-promote-repos/)" workflow is similar to "[distribution-promote-artifacts](https://build.ci.opensearch.org/job/distribution-promote-artifacts/)", with a focus on publishing both the Debian-based APT repository and the RedHat-based YUM repository, using the same Linux DEB and Linux RPM artifacts above. The APT repository is generated using `aptly`, while the YUM repository is updated through `createrepo`. Subsequently, both repositories are uploaded to the same production S3 bucket, allowing for access in a similar manner.

##### **2.1.5.5 Docker-promotion and Docker-copy**
The "[docker-promotion](https://build.ci.opensearch.org/job/docker-promotion/)" workflow takes a list of staging images (e.g. `opensearch:3.11.0.12345`) and triggers multiple "[docker-copy](https://build.ci.opensearch.org/job/docker-copy/)" workflows to copy each image from the `opensearchstaging` registry to the production [opensearchproject](https://hub.docker.com/u/opensearchproject) Docker Hub and `public.ecr.aws/opensearchproject` Amazon ECR repositories. Each image is tagged with the release version and, optionally, the major version (`TAG_MAJOR_VERSION`) and `latest` (`TAG_LATEST`).

##### **2.1.5.6 Publish-to-maven**
The "[publish-to-maven](https://build.ci.opensearch.org/job/publish-to-maven/)" workflow starts by fetching all maven artifacts of the RC build from the staging S3 bucket. It then signs all the .jar and .pom files, bundles the artifacts and uploads them to the [Sonatype Central Publisher Portal](https://central.sonatype.com) API with automatic publishing enabled, so they are released to Maven Central once Sonatype's validation passes. Large uploads are split into parts of up to 500MB, and versions that are already published to Maven Central are skipped.


![2-1-5-flow](images/2-1-5-flow.png)

### 2.2 Standalone Component Release

As for **Standalone Component Release**, majority of the workflows are using GitHub Actions. You can get more information by reading this blog: https://opensearch.org/blog/standalone-components-release-process/.



## 3. Conclusion

We welcome community feedback and contributions, not only to improve the OpenSearch Project Release Infrastructure but also to reflect on our current achievements. As part of the open-source community, we are actively seeking new perspectives to review and oversee our progress while embracing our commitment to even greater openness. With your assistance, we are confident that the OpenSearch Project will continue to evolve while delivering high-quality products efficiently to the community.
