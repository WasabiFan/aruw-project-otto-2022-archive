IMAGE_VERSION := "$(shell ./get-new-version.sh)"

build:
	time docker build . --tag aruw/project-otto-ci

size:
	docker inspect aruw/project-otto-ci | jq '.[].Size' | awk '{ printf "%.2f GiB\n", $1/1024/1024/1024; }'

publish:
	docker tag aruw/project-otto-ci aruw/project-otto-ci:$(IMAGE_VERSION)
	docker push aruw/project-otto-ci:$(IMAGE_VERSION)
