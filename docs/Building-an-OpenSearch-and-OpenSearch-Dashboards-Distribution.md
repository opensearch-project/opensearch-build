The distribution workflow builds a complete OpenSearch and OpenSearch Dashboards distribution from source. This system performs a top-down [build](https://github.com/opensearch-project/opensearch-build/tree/main/src/build_workflow) of all components required for a specific OpenSearch and OpenSearch Dashboards release, then [assembles](https://github.com/opensearch-project/opensearch-build/tree/main/src/assemble_workflow/) a distribution. The input to the system is a manifest that defines the order in which components should be built. All manifests for our current releases are placed in [manifests folder](https://github.com/opensearch-project/opensearch-build/tree/main/manifests). For older versions, please see [legacy-manifests](https://github.com/opensearch-project/opensearch-build/tree/main/legacy-manifests) folder.
  
### What are manifests?
Before we start to build, let's understand what is manifest and the types of manifest that you will come across. 
Manifests are the single source of truth for building and testing the distributions. There are 3 types of manifest, each with a difference schema.
  
* **_Input Manifest_** : As the name suggests, input manifest is the starting point and source of building OpenSearch and OpenSearch Dashboard distributions. See the [schema](https://github.com/opensearch-project/opensearch-build/blob/main/src/manifests/input_manifest.py#L13-L39) of the input manifest. This manifest consist of CI docker image that contains all the dependencies to build an OpenSearch and OpenSearch Dashboard distribution. It also contains the components' GitHub repository URLs, reference to build, basic CI checks as well as platforms the components supports. 
  
* **_Build Manifest_** : Build Manifest is the interim manifest that is generated after components are built. See the [schema](https://github.com/opensearch-project/opensearch-build/blob/main/src/manifests/build_manifest.py#L17-L42) for build manifest. You can find those manifests in `builds` folder locally. This manifest contains interim artifacts such as zips, libraries, maven artifacts, etc. See sample [build manifest](https://github.com/opensearch-project/opensearch-build/blob/main/tests/data/opensearch-build-2.0.0-rc1.yml).
  
* **_Distribution Manifest_** : Distribution manifest, as the name suggests is the final manifest bundles with the distribution. See the [schema](https://github.com/opensearch-project/opensearch-build/blob/main/src/manifests/bundle_manifest.py#L15-L36) for the distribution manifest. This manifest contains all the information about a distribution and the components bundled in that distribution. 
  
### Building from Source
  
Input manifests are the source of building the distributions. Each input manifest also contains the docker image that can be used to build these distributions and avoid installing bunch of packages. See the `ci` section of an input manifest, e.g. [opensearch-3.11.0.yml](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/3.11.0/opensearch-3.11.0.yml), for the CI image of each platform along with the java version used to build the distribution.
  
To run locally:
```bash
  docker run -it --entrypoint bash opensearchstaging/ci-runner:ci-runner-almalinux8-opensearch-build-v1
```
The same CI images are also available on [Amazon ECR Public](https://gallery.ecr.aws/opensearchstaging/ci-runner), which avoids Docker Hub rate limits:

```bash
  docker run -it --entrypoint bash public.ecr.aws/opensearchstaging/ci-runner:ci-runner-almalinux8-opensearch-build-v1
```
Once you are inside the container set JAVA_HOME as stated in the `args` of the CI image in the [manifest](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/3.11.0/opensearch-3.11.0.yml):
```
export JAVA_HOME=/opt/java/openjdk-25
git clone https://github.com/opensearch-project/opensearch-build.git
```

Then build from source:
  
```bash
./build.sh manifests/3.11.0/opensearch-3.11.0.yml 
```
_Please note that in order to build any plugin, core needs to be build as a dependency for non-snapshot version. Hence, it is recommended to build core along with plugin. Example:_
```
./build.sh manifests/3.11.0/opensearch-3.11.0.yml --component OpenSearch common-utils
./build.sh manifests/3.11.0/opensearch-dashboards-3.11.0.yml --component OpenSearch-Dashboards observabilityDashboards
```

Additional arguments:

```
optional arguments:
  -h, --help            show this help message and exit
  -l, --lock            Generate a stable reference manifest.
  -s, --snapshot        Build snapshot.
  -c [COMPONENTS ...], --component [COMPONENTS ...]
                        Rebuild one or more components.
  --keep                Do not delete the working temporary directory.
  -p {linux,darwin,windows}, --platform {linux,darwin,windows}
                        Platform to build.
  -a {x64,arm64}, --architecture {x64,arm64}
                        Architecture to build.
  -v, --verbose         Show more verbose output.
  -d {tar,zip,rpm,deb}, --distribution {tar,zip,rpm,deb}
                        Distribution to build.
  --skip-artifact-check
                        Skip artifact checks when building components and
                        plugins.
  --continue-on-error   Do not fail the distribution build on any plugin
                        component failure.
  --parallel [PARALLEL]
                        Build components in parallel using a dependency graph.
                        Optionally specify max workers (default: 4).
  -i, --incremental     Given previous build artifacts are present, build
                        incrementally.
```

Note: macOS (`-p darwin`) builds are only supported on `arm64`; macOS x64 is no longer built.
  
This builds OpenSearch 3.11.0 from source, placing the output into `./<distribution>/builds/opensearch` (`./tar/builds/opensearch` by default), including the build manifest `manifest.yml`. 
  
See [build workflow](https://github.com/opensearch-project/opensearch-build/tree/main/src/build_workflow) for more information.
  
### Assembling a Distribution 
  
The assembling step takes output from the build step, installs the plugins on top of the min artifact, and assembles a full distribution. The platform, architecture and distribution type come from the build manifest, so they are not passed again. The build manifest must sit inside the `builds/<product>` directory produced by the build step, next to its `dist`, `plugins`, `core-plugins` and `maven` subdirectories, because artifact paths are resolved relative to it.

The output is written to `<distribution>/dist/<product>`, for example `./tar/dist/opensearch`:

```
tar/dist/opensearch/
  opensearch-<version>-<platform>-<architecture>.tar.gz   <- assembled distribution (.tar.gz, .zip, .rpm or .deb, depending on the build manifest)
  manifest.yml                                            <- bundle manifest describing the min bundle and all installed plugins and their locations
```

Arguments:

```
positional arguments:
  manifest              Manifest file.

optional arguments:
  -h, --help            show this help message and exit
  -b BASE_URL, --base-url BASE_URL
                        The base url to download the artifacts.
  --keep                Do not delete the working temporary directory.
  -v, --verbose         Show more verbose output.
```

* `manifest`: path to the build manifest (not the input manifest).
* `-b, --base-url`: when set, the artifact locations recorded in the bundle manifest are URLs under this base instead of local file paths. The CI sets it to the artifact root of the build, e.g. `https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/<version>/<build_number>/<platform>/<architecture>`, so the published bundle manifest points to downloadable artifacts. Leave it unset for local builds.
* `--keep`: keep the temporary working directory, which is useful to inspect the extracted distribution when assembling fails.
* `-v, --verbose`: show debug logging.

To build and assemble another distribution type, pass the same `-d` to the build step and use that directory for assembling, for example:

```bash
./build.sh manifests/3.11.0/opensearch-3.11.0.yml -d rpm
./assemble.sh rpm/builds/opensearch/manifest.yml
```

Components can perform additional install steps during assembling through an `install.sh` script in [scripts/components/<component-name>](https://github.com/opensearch-project/opensearch-build/tree/main/scripts/components); components without one use the no-op [scripts/default/install.sh](https://github.com/opensearch-project/opensearch-build/blob/main/scripts/default/install.sh).
  
See [assemble workflow](https://github.com/opensearch-project/opensearch-build/tree/main/src/assemble_workflow) for more information.
  
#### CI/CD Environment
  
We use Jenkins as our CI/CD infrastructure to build, test and release OpenSearch and OpenSearch Dashboards. The build, test and release workflows run on [build.ci.opensearch.org](https://build.ci.opensearch.org/); `gradle-check`, `gradle-check-flaky-test-detector` and `manifest-update` run on [jenkins.opensearch.org](https://jenkins.opensearch.org/). Both require authentication for read-only access as well. Please log in using your GitHub account. See the [Jenkins Job Catalog](Jenkins-Job-Catalog) for every job and its associated Jenkinsfile.
  
We build, assemble, and test our artifacts on docker containers. We provide docker files in [docker/ci](https://github.com/opensearch-project/opensearch-build/tree/main/docker/ci) folder, and images on the [staging Docker Hub repository](https://hub.docker.com/r/opensearchstaging/ci-runner/) and the [staging Amazon ECR Public repository](https://gallery.ecr.aws/opensearchstaging/ci-runner) (`public.ecr.aws/opensearchstaging/ci-runner`). All Jenkins pipelines can be found in [jenkins](https://github.com/opensearch-project/opensearch-build/tree/main/jenkins). The Jenkins is deployed using infrastructure as a Code and can be found in [opensearch-ci](https://github.com/opensearch-project/opensearch-ci) repository.

  
#### Build Numbers
  
The distribution url and the build output manifest include a Jenkins auto-incremented build number. For example, the [manifest](https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.2.0/5905/linux/x64/rpm/dist/opensearch/manifest.yml) from [OpenSearch build 5905](https://build.ci.opensearch.org/job/distribution-build-opensearch/5905/) contains the following.
  
```yml
build:
  name: OpenSearch
  version: 2.2.0
  platform: linux
  architecture: x64
  distribution: rpm
  id: '5905'
```

### Where to find the nightly artifacts?

Below are the details where you can find the nighly artifacts build for OpenSearch and OpenSearch-Dashboards distribution. 
Please note that since these nightly artifacts, they are not recommended for production use.

#### OpenSearch-Min Snapshots
  
Snapshots for OpenSearch core/min are published by the [publish-opensearch-min-snapshots](https://build.ci.opensearch.org/job/publish-opensearch-min-snapshots/) workflow (every 4 hours for the version in development, and after each OpenSearch distribution build). They can be downloaded and used in CI's, local development, etc using below links:
  
Linux:
```
https://artifacts.opensearch.org/snapshots/core/opensearch/<version>-SNAPSHOT/opensearch-min-<version>-SNAPSHOT-linux-x64-latest.tar.gz
https://artifacts.opensearch.org/snapshots/core/opensearch/<version>-SNAPSHOT/opensearch-min-<version>-SNAPSHOT-linux-arm64-latest.tar.gz
```
Macos:
```
https://artifacts.opensearch.org/snapshots/core/opensearch/<version>-SNAPSHOT/opensearch-min-<version>-SNAPSHOT-darwin-arm64-latest.tar.gz
```
  
Windows:
```
https://artifacts.opensearch.org/snapshots/core/opensearch/<version>-SNAPSHOT/opensearch-min-<version>-SNAPSHOT-windows-x64-latest.zip
```

#### Latest Distributions Builds

For bundled artifacts, here are some examples for Linux and Windows:
Replace the version and architecture as per your needs.
**OpenSearch:**
* Linux Tar: https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.4.0/latest/linux/x64/tar/dist/opensearch/opensearch-2.4.0-linux-x64.tar.gz
* Windows Zip: https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.4.0/latest/windows/x64/zip/dist/opensearch/opensearch-2.4.0-windows-x64.zip

**OpenSearch-Dashboards:**
* Linux Tar: https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/2.14.0/latest/linux/x64/tar/dist/opensearch-dashboards/opensearch-dashboards-2.14.0-linux-x64.tar.gz
* Windows Zip: https://ci.opensearch.org/ci/dbc/distribution-build-opensearch-dashboards/2.14.0/latest/windows/x64/zip/dist/opensearch-dashboards/opensearch-dashboards-2.14.0-windows-x64.zip
  
Use the `latest` keyword in the URL to obtain the latest nightly build for a given version. For example https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.12.0/latest/linux/x64/rpm/dist/opensearch/manifest.yml redirects to [build 9234](https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.12.0/9234/linux/x64/rpm/dist/opensearch/manifest.yml) at the time of writing this.

<details><summary>See the details about "latest" in above URLs</summary>
<p>

The `latest` keyword is resolved to a specific build number by checking an `index.json` [file](https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.12.0/index/linux/x64/tar/index.json). This file is maintained individually for each platform, architecture and distribution. The index.json file has contents similar to

```
{"latest":"9445"}
```

The resolution logic is implemented in the [CloudFront URL rewriter](https://github.com/opensearch-project/opensearch-ci/tree/main/resources/cf-url-rewriter). 
The TTL (time to live) is set to `5 mins` which means that the `latest` url may need up to 5 mins to get new contents after `index.json` is updated.
  
All the artifacts accessible through the regular distribution URL can be accessed by the `latest` URL. This includes both OpenSearch Core, OpenSearch Dashboards Core and their plugins. 
  
For example, you can download the latest .tar.gz distribution build of OpenSearch 2.12.0 directly at https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.12.0/latest/linux/x64/tar/dist/opensearch/opensearch-2.12.0-linux-x64.tar.gz, without having to first download and parse the [complete build manifest](https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.12.0/latest/linux/x64/tar/dist/opensearch/manifest.yml).

</p>
</details> 
  
For plugin artifacts, you can also use the `latest` keyword to get the latest plugin artifacts with a known version. E.g. in order to get performance-analyzer x64 tarball artifacts for 2.1.0, you can obtain it with link https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.1.0/latest/linux/x64/tar/builds/opensearch/plugins/opensearch-performance-analyzer-2.1.0.0.zip, which will redirect you to https://ci.opensearch.org/ci/dbc/distribution-build-opensearch/2.1.0/5757/linux/x64/tar/builds/opensearch/plugins/opensearch-performance-analyzer-2.1.0.0.zip.

#### Docker images

Docker images built by the OpenSearch Project are published to two kinds of repositories, each available on both Docker Hub and Amazon ECR Public:

| Type | Docker Hub | Amazon ECR Public |
|---|---|---|
| Staging (nightly builds, release candidates, CI images) | [opensearchstaging](https://hub.docker.com/u/opensearchstaging) | [public.ecr.aws/opensearchstaging](https://gallery.ecr.aws/opensearchstaging/) |
| Production (released images) | [opensearchproject](https://hub.docker.com/u/opensearchproject) | [public.ecr.aws/opensearchproject](https://gallery.ecr.aws/opensearchproject) |

These include the OpenSearch and OpenSearch-Dashboards images as well as other project images such as `opensearch-benchmark`, `data-prepper`, `opensearch-operator` and `remote-vector-index-builder`. The staging repositories also host the [ci-runner](https://gallery.ecr.aws/opensearchstaging/ci-runner) images used to build and test the distributions (see [Building from Source](#building-from-source)).

The nightly build images for OpenSearch and OpenSearch-Dashboards are tagged with the version (e.g. `3.11.0`). Release candidate images are also tagged with the distribution build number (e.g. `3.11.0.12345`) so that later nightly builds do not override them. See [OpenSearch](https://hub.docker.com/r/opensearchstaging/opensearch/tags) and [OpenSearch-Dashboards](https://hub.docker.com/r/opensearchstaging/opensearch-dashboards/tags) staging images.
