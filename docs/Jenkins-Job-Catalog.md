# Jenkins Job Catalog

This page lists every Jenkins job used to build, test and release the OpenSearch and OpenSearch Dashboards distributions, the Jenkinsfile that defines it, how it is triggered, and the main [opensearch-build-libraries](https://github.com/opensearch-project/opensearch-build-libraries) functions it uses. For how the jobs fit together, see the [OpenSearch Project Build System Quick Overview](OpenSearch-Project-Build-System-Quick-Overview).

## Jenkins instances

| Jenkins | Jobs |
|---|---|
| [build.ci.opensearch.org](https://build.ci.opensearch.org/) | All jobs on this page except the three below. |
| [jenkins.opensearch.org](https://jenkins.opensearch.org/) | `gradle-check`, `gradle-check-flaky-test-detector` and `manifest-update`. |

Both instances require logging in with your GitHub account, including for read-only access.

Jenkinsfiles named `*-lf.jenkinsfile` are the versions prepared for [jenkins.opensearch.org](https://jenkins.opensearch.org/). While a job still runs on [build.ci.opensearch.org](https://build.ci.opensearch.org/), the Jenkinsfile it uses is the copy under [jenkins/legacy/build.ci.backups](https://github.com/opensearch-project/opensearch-build/tree/main/jenkins/legacy/build.ci.backups), which is listed in the tables below. The two copies run the same steps; they differ only in the images, registries and credentials they use.

Each Jenkinsfile declares its job name and purpose in `// @job-name:` and `// @description:` comments at the top of the file.

## Build

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [check-for-build](https://build.ci.opensearch.org/job/check-for-build/) | [check-for-build.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/check-for-build.jenkinsfile) | `parameterizedCron`, one entry per input manifest | `getManifestSHA`, `buildUploadManifestSHA` | Triggers the distribution build when the locked input manifest has changed since the last build. |
| [distribution-build-opensearch](https://build.ci.opensearch.org/job/distribution-build-opensearch/) | [opensearch/distribution-build.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/distribution-build.jenkinsfile) | check-for-build, `buildRC` release chore, manual | `buildAssembleUpload`, `buildArchive`, `archiveAssembleUpload`, `buildDockerImage`, `uploadIndexFile`, `publishDistributionBuildResults`, `updateBuildFailureIssues` | Builds and assembles the OpenSearch distribution for given or all distributions, platforms and architecture, then triggers docker, integ, smoke and BWC tests. |
| [distribution-build-opensearch-dashboards](https://build.ci.opensearch.org/job/distribution-build-opensearch-dashboards/) | [opensearch-dashboards/distribution-build.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch-dashboards/distribution-build.jenkinsfile) | check-for-build, `buildRC` release chore, manual | Same as above | Builds and assembles the OpenSearch Dashboards distribution for given or all distributions, platforms and architecture, then triggers docker, integ, smoke and BWC tests. |
| [publish-opensearch-min-snapshots](https://build.ci.opensearch.org/job/publish-opensearch-min-snapshots/) | [opensearch/publish-min-snapshots.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/publish-min-snapshots.jenkinsfile) | Every 4 hours, and by distribution-build-opensearch | `buildManifest`, `uploadMinSnapshotsToS3` | Publishes `opensearch-min` snapshots for Linux x64/arm64, macOS arm64 and Windows x64 to `artifacts.opensearch.org/snapshots/core/opensearch/`. |

## Docker

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [docker-build](https://build.ci.opensearch.org/job/docker-build/) | [legacy/build.ci.backups/docker/docker-build.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/docker/docker-build.jenkinsfile) | Distribution builds (`buildDockerImage`), manual | | Builds multi-arch docker images from the TAR artifacts and pushes them to the `opensearchstaging` registry. |
| [docker-scan](https://build.ci.opensearch.org/job/docker-scan/) | [legacy/build.ci.backups/docker/docker-scan.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/docker/docker-scan.jenkinsfile) | After every docker-build from a distribution build, manual | `scanDockerImage` | Scans an image for vulnerabilities with Trivy and attaches the TXT and JSON reports to each run. |
| [docker-copy](https://build.ci.opensearch.org/job/docker-copy/) | [legacy/build.ci.backups/docker/docker-copy.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/docker/docker-copy.jenkinsfile) | `buildDockerImage` (build number tag), docker-promotion, manual | `copyContainer` | Copies an image, or all its tags, between Docker Hub and ECR registries. |
| [docker-re-release](https://build.ci.opensearch.org/job/docker-re-release/) | [legacy/build.ci.backups/docker/docker-re-release.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/docker/docker-re-release.jenkinsfile) | Monthly, on the 15th, for the 2.x and 3.x images of each product | `patchDockerImage` | Rebuilds the current production image on an updated base image and promotes it again. |

## Test

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [integ-test](https://build.ci.opensearch.org/job/integ-test/) | [opensearch/integ-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/integ-test.jenkinsfile) | distribution-build-opensearch, manual | `runIntegTestScript`, `uploadTestResults`, `createUploadTestReportManifest`, `publishIntegTestResults` | Runs each OpenSearch plugin's integration tests against the distribution. Validates the artifacts first unless `VALIDATE_ARTIFACTS` is unchecked. |
| [integ-test-opensearch-dashboards](https://build.ci.opensearch.org/job/integ-test-opensearch-dashboards/) | [opensearch-dashboards/integ-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch-dashboards/integ-test.jenkinsfile) | distribution-build-opensearch-dashboards, manual | `runIntegTestScriptForOSD`, `uploadTestResults`, `createUploadTestReportManifest`, `publishIntegTestResults` | Runs the OpenSearch Dashboards and its plugin's integration tests against the distribution. |
| [integ-test-notification](https://build.ci.opensearch.org/job/integ-test-notification/) | [integ-test-notification.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/integ-test-notification.jenkinsfile) | After every integ-test and integ-test-opensearch-dashboards run | `updateIntegTestFailureIssues` | Creates, updates or closes the `[AUTOCUT] Integration Test Failed` issues from the indexed test results. |
| [smoke-test](https://build.ci.opensearch.org/job/smoke-test/) | [legacy/build.ci.backups/opensearch/smoke-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/opensearch/smoke-test.jenkinsfile) | distribution-build-opensearch (Linux), manual | `runSmokeTestScript`, `publishSmokeTestResults` | Runs the smoke test specs (basic API checks per plugin) against an OpenSearch distribution. |
| [bwc-test](https://build.ci.opensearch.org/job/bwc-test/) | [opensearch/bwc-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/bwc-test.jenkinsfile) | distribution-build-opensearch, manual | `runBwcTestScript` | Runs backward compatibility tests for OpenSearch components. |
| [bwc-test-opensearch-dashboards](https://build.ci.opensearch.org/job/bwc-test-opensearch-dashboards/) | [opensearch-dashboards/bwc-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch-dashboards/bwc-test.jenkinsfile) | distribution-build-opensearch-dashboards, manual | `runBwcTestScript` | Runs backward compatibility tests for OpenSearch Dashboards components. |
| [distribution-validation](https://build.ci.opensearch.org/job/distribution-validation/) | [legacy/build.ci.backups/validate-artifacts/validate-artifacts.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/validate-artifacts/validate-artifacts.jenkinsfile) | RC distribution builds, integ tests, central-release-promotion, manual | `validateArtifacts` | Installs and starts TAR, RPM, YUM, DEB, ZIP or Docker artifacts (staging or production) and checks that the cluster comes up. |

## Benchmark

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [benchmark-test](https://build.ci.opensearch.org/job/benchmark-test/) | [opensearch/benchmark-test.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-test.jenkinsfile) | Nightly `parameterizedCron`, manual | `runBenchmarkTestScript` | Provisions a cluster with opensearch-cluster-cdk and runs an opensearch-benchmark workload against it. |
| [benchmark-test-ai-ml](https://build.ci.opensearch.org/job/benchmark-test-ai-ml/) | [opensearch/benchmark-test-vectorsearch.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-test-vectorsearch.jenkinsfile) | Nightly `parameterizedCron`, manual | `runBenchmarkTestScript` | Vector search (k-NN, neural search) benchmarks. |
| [benchmark-pull-request](https://build.ci.opensearch.org/job/benchmark-pull-request/) | [opensearch/benchmark-pull-request.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-pull-request.jenkinsfile) | Generic webhook for pull request runs; nightly `parameterizedCron` for baseline runs | `runBenchmarkTestScript`, `getCompareBenchmarkIds` | Benchmarks a pull request artifact and triggers benchmark-compare against its nightly baseline. |
| [benchmark-compare](https://build.ci.opensearch.org/job/benchmark-compare/) | [opensearch/benchmark-compare.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-compare.jenkinsfile) | benchmark-pull-request, manual | `runBenchmarkTestScript` | Compares a baseline and a contender test execution and comments the result on the pull request. |
| [benchmark-test-endpoint](https://build.ci.opensearch.org/job/benchmark-test-endpoint/) | [opensearch/benchmark-test-endpoint.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/opensearch/benchmark-test-endpoint.jenkinsfile) | `parameterizedCron`, manual | `runBenchmarkTestScript` | Runs a workload against an existing cluster endpoint (basic auth or SigV4). |

## Gradle Check (jenkins.opensearch.org)

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [gradle-check](https://jenkins.opensearch.org/job/gradle-check/) | [OpenSearch/.ci/jenkins/gradle-check.jenkinsfile](https://github.com/opensearch-project/OpenSearch/blob/main/.ci/jenkins/gradle-check.jenkinsfile) | Generic webhook from the OpenSearch [gradle-check GitHub Action](https://github.com/opensearch-project/OpenSearch/blob/main/.github/workflows/gradle-check.yml) | | Runs `./gradlew check` for OpenSearch Core pull requests. |
| [gradle-check-flaky-test-detector](https://jenkins.opensearch.org/job/gradle-check-flaky-test-detector/) | [gradle/gradle-check-flaky-test-issue-creation-lf.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/gradle/gradle-check-flaky-test-issue-creation-lf.jenkinsfile) | Every 6 hours | `gradleCheckFlakyTestDetector` | Creates or updates one GitHub issue per test class that failed in post-merge gradle-check runs over the last 30 days. Example of the created [GitHub issue](https://github.com/opensearch-project/OpenSearch/issues/14324).|

## Promotion

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [central-release-promotion](https://build.ci.opensearch.org/job/central-release-promotion/) | [release-workflows/release-promotion.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-promotion.jenkinsfile) | Manual | | Validates staging artifacts, promotes repos, artifacts and docker images, validates production artifacts and triggers Maven publishing. |
| [distribution-promote-artifacts](https://build.ci.opensearch.org/job/distribution-promote-artifacts/) | [release-workflows/promote-artifacts.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/promote-artifacts.jenkinsfile) | central-release-promotion, manual | `promoteArtifacts`, `createSha512Checksums`, `createSignatureFiles` | Signs the TAR, RPM, DEB and ZIP artifacts of an RC and uploads them to the production S3 bucket. |
| [distribution-promote-repos](https://build.ci.opensearch.org/job/distribution-promote-repos/) | [release-workflows/promote-repos.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/promote-repos.jenkinsfile) | central-release-promotion, manual | `promoteRepos` | Adds the RC's packages to the APT (`aptly`) and YUM (`createrepo`) repositories, signs and uploads them. |
| [docker-promotion](https://build.ci.opensearch.org/job/docker-promotion/) | [legacy/build.ci.backups/release-workflows/promote-docker-ecr.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/release-workflows/promote-docker-ecr.jenkinsfile) | central-release-promotion, docker-re-release, manual | `promoteContainer` | Copies the RC images to the production Docker Hub and ECR repositories with the version, major version and `latest` tags. |
| [publish-to-maven](https://build.ci.opensearch.org/job/publish-to-maven/) | [legacy/build.ci.backups/release-workflows/publish-to-maven.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/release-workflows/publish-to-maven.jenkinsfile) | central-release-promotion, manual | `publishToMaven` | Signs the OpenSearch maven artifacts and publishes them to Maven Central. |

## Release automation

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [manifest-update](https://jenkins.opensearch.org/job/manifest-update/) | [manifests-update-lf.jenkinsFile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/manifests-update-lf.jenkinsFile) | Daily (jenkins.opensearch.org) | | Checks for new OpenSearch and OpenSearch-Dashboards versions and auto-generates the respective input manifests. |
| [release-branch-creation](https://build.ci.opensearch.org/job/release-branch-creation/) | [release-workflows/release-branch.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-branch.jenkinsfile) | Manual | | Creates the release branch in every component repository, from a build manifest's commits or a source branch. |
| [release-manifest-commit-lock](https://build.ci.opensearch.org/job/release-manifest-commit-lock/) | [legacy/build.ci.backups/release-workflows/release-manifest-commit-lock.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/release-workflows/release-manifest-commit-lock.jenkinsfile) | Manual, distribution-release-tag-creation | | Opens a pull request locking the input manifest refs (`MATCH_BUILD_MANIFEST`, `UPDATE_TO_RECENT_COMMITS`, `UPDATE_TO_TAGS`, `UPDATE_TO_RELEASE_BRANCH`). |
| [distribution-release-chores](https://build.ci.opensearch.org/job/distribution-release-chores/) | [release-workflows/release-chores.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-chores.jenkinsfile) | Manual, OSCAR | `checkRequestAssignReleaseOwners`, `checkReleaseIssues`, `checkReleaseNotes`, `checkDocumentationIssues`, `checkDocumentationPullRequests`, `checkCodeCoverage`, `checkIntegTestResultsOverview`, `buildRC`, `addRcDetailsComment` | Runs one release chore for a version. See [Release chores](#release-chores). |
| [release-notes-generate](https://build.ci.opensearch.org/job/release-notes-generate/) | [release-workflows/release-notes-generate.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-notes-generate.jenkinsfile) | Manual, `checkReleaseNotes` chore (`create`) | | Generates component release notes with a Bedrock model from the commits since `BASE_REF` or `GIT_LOG_DATE`, and opens a pull request in each component repository. |
| [release-notes-tracker](https://build.ci.opensearch.org/job/release-notes-tracker/) | [legacy/build.ci.backups/release-workflows/release-notes-check.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/release-workflows/release-notes-check.jenkinsfile) | Manual, `checkReleaseNotes` chore (`compile`) | | `check` reports release notes status per component (optionally as a release issue comment); `compile` opens the consolidated release notes pull request. |
| [release-schedule-register](https://build.ci.opensearch.org/job/release-schedule-register/) | [legacy/build.ci.backups/release-workflows/release-schedule.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/release-workflows/release-schedule.jenkinsfile) | Daily | `registerReleaseSchedule` | Registers each release on [opensearch.org/releases.html](https://opensearch.org/releases.html) into the `opensearch_release_schedule` index. |
| [distribution-release-state](https://build.ci.opensearch.org/job/distribution-release-state/) | [release-workflows/release-state.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-state.jenkinsfile) | Daily for all active releases, hourly for the release in progress, OSCAR for decisions | `indexReleaseState`, `updateReleaseIssue`, `recordReleaseDecision` | Indexes each entrance and exit criterion into `opensearch_release_state`, updates the release issue, and records Go / No-Go decisions. See [Release Readiness](OpenSearch-Project-Build-System-Quick-Overview#2162-release-readiness). |
| [distribution-release-tag-creation](https://build.ci.opensearch.org/job/distribution-release-tag-creation/) | [release-workflows/release-tag.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/release-workflows/release-tag.jenkinsfile) | Manual, after the release | `createReleaseTag` | Tags every component at the commit recorded in the released distribution manifest, then runs release-manifest-commit-lock with `UPDATE_TO_TAGS`. |

### Release chores

The [distribution-release-chores](https://build.ci.opensearch.org/job/distribution-release-chores/) workflow takes three parameters: `RELEASE_VERSION` (required), `RELEASE_CHORE` and `ACTION`, whose choices depend on the chore. Chores that work per component read the components from the version's OpenSearch and OpenSearch Dashboards input manifests, and most of them read the component release issues and owners from the `opensearch_release_metrics` index on the metrics cluster.

<table>
<thead><tr><th>Chore</th><th>Action</th><th>What it does</th></tr></thead>
<tbody>
<tr><td rowspan="3"><code>checkReleaseOwners</code></td><td><code>check</code></td><td>Lists the components whose release issue has no owner.</td></tr>
<tr><td><code>request</code></td><td>Comments on the release issues that have no owner, tagging the component's maintainers to pick one.</td></tr>
<tr><td><code>assign</code></td><td>Assigns one of the component's maintainers at random to each release issue that has no owner.</td></tr>
<tr><td rowspan="2"><code>checkReleaseIssues</code></td><td><code>check</code></td><td>Lists the components that do not have a release issue for the version.</td></tr>
<tr><td><code>create</code></td><td>Creates the missing component release issues.</td></tr>
<tr><td rowspan="4"><code>checkReleaseNotes</code></td><td><code>check</code></td><td>Lists the components that are missing release notes for the version.</td></tr>
<tr><td><code>notify</code></td><td>Same as <code>check</code>, and also comments on the release issue of each component that is missing release notes.</td></tr>
<tr><td><code>create</code></td><td>Runs <a href="https://build.ci.opensearch.org/job/release-notes-generate/">release-notes-generate</a> for the OpenSearch and OpenSearch Dashboards input manifests, to open release notes pull requests in each of the component repositories. Requires <code>GIT_LOG_DATE</code>.</td></tr>
<tr><td><code>compile</code></td><td>Runs <a href="https://build.ci.opensearch.org/job/release-notes-tracker/">release-notes-tracker</a> with <code>compile</code>, to open the consolidated release notes pull request.</td></tr>
<tr><td rowspan="2"><code>checkDocumentation</code></td><td><code>check</code></td><td>Lists the open <a href="https://github.com/opensearch-project/documentation-website">documentation-website</a> issues labeled with the version that have no linked pull request.</td></tr>
<tr><td><code>notify</code></td><td>Comments on each of those issues to ask the author or assignee for the pull request.</td></tr>
<tr><td rowspan="1"><code>checkDocumentationPullRequests</code></td><td><code>check</code></td><td>Lists the open documentation-website pull requests labeled with the version that are not yet marked done.</td></tr>
<tr><td rowspan="2"><code>checkCodeCoverage</code></td><td><code>check</code></td><td>Lists the components that are not reporting code coverage for the release branch, from the codecov metrics on the metrics cluster.</td></tr>
<tr><td><code>notify</code></td><td>Comments on the release issues of those components.</td></tr>
<tr><td rowspan="1"><code>checkIntegTestResultsOverview</code></td><td><code>check</code></td><td>Produces an overview of the integration test results of the latest RC for every component, platform, architecture and distribution.</td></tr>
<tr><td rowspan="3"><code>buildRC</code></td><td><code>both</code></td><td>Builds the next OpenSearch and OpenSearch Dashboards release candidates. Reads the last RC number from the metrics cluster and triggers the distribution builds with <code>RC_NUMBER</code> incremented by one, <code>linux windows</code> platforms, <code>tar rpm deb zip</code> distributions with tests on all of them, <code>BUILD_DOCKER=build_docker_with_build_number_tag</code> and <code>CONTINUE_ON_ERROR=false</code>.</td></tr>
<tr><td><code>opensearch</code></td><td>Same as <code>both</code>, for OpenSearch only.</td></tr>
<tr><td><code>opensearch-dashboards</code></td><td>Same as <code>both</code>, for OpenSearch Dashboards only.</td></tr>
<tr><td rowspan="1"><code>addRcDetailsComment</code></td><td><code>add</code></td><td>Comments the latest OpenSearch and OpenSearch Dashboards RC build numbers, artifact links and docker scan results on the release issue.</td></tr>
</tbody>
</table>

## Infrastructure

| Job | Jenkinsfile | Trigger | Main library functions | Purpose |
|---|---|---|---|---|
| [packer-build](https://build.ci.opensearch.org/job/packer-build/) | [legacy/build.ci.backups/packer/packer-build.jenkinsfile](https://github.com/opensearch-project/opensearch-build/blob/main/jenkins/legacy/build.ci.backups/packer/packer-build.jenkinsfile) | Manual | | Builds the Jenkins agent AMIs with Packer. |
