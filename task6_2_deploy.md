Create detailed docs to  deploy to GCP with gcloud commands. 
The goal is to deploy modernized application image to Artifact Registry


After validating the modernized application locally, your team must publish the container image to Artifact Registry so it can be used for deployment in later stages.

1. Create an Artifact Registry Docker repository named cymbal-retail-app-repo in the us-east1 region.
2. Build a container image for the modernized customer application using the approved Dockerfile with Cloud Build.
3. Tag the container image using the following image name format:
`us-east1-docker.pkg.dev/qwiklabs-gcp-02-6a2e7ca88bce/cymbal-retail-app-repo/cymbal-customer-api:latest`

4. Push the container image to the Artifact Registry repository.
Confirm that the cymbal-customer-api image is available in the cymbal-retail-app-repo and ready for deployment.

