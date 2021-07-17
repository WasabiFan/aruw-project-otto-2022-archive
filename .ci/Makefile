IMAGE_VERSION := "$(shell ./get-new-version.sh)"

build:
	time docker build . --tag aruw/project-otto-ci

publish:
	docker tag aruw/project-otto-ci aruw/project-otto-ci:$(IMAGE_VERSION)
	docker push aruw/project-otto-ci:$(IMAGE_VERSION)
