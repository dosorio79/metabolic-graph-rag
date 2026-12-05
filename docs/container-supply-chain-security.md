# Container supply-chain security (v1.0)

- Use immutable OCI manifest digests after checking the registry, not guessed hashes. Exact tags alone are not immutable.
- External downloads must have a pinned version and trusted committed SHA-256 digests for supported architectures. Verify before extraction or execution.
- Install Python dependencies from the committed lockfile; preserve runtime-only dependency boundaries. Do not silently regenerate lockfiles or introduce unrelated upgrades.
- Keep existing image checks and validate changed images before deployment. Avoid application releases for CI-only maintenance.

## API runtime

The API image installs the Linux Python 3.12 dependency closure of its six existing direct runtime requirements from uv.lock, with exact versions and hashes. Airflow and other orchestration dependencies are intentionally excluded. When updating uv.lock, review and regenerate backend/requirements-runtime.txt; pip rejects missing hashes or incompatible dependencies. Existing Docker smoke CI validates the image. OCI base image digests still require registry verification.
