# use ubuntu as base image
FROM ubuntu:22.04

# avoid interactive prompts during install
ENV DEBIAN_FRONTEND=noninteractive

# install python and pip
RUN apt-get update && apt-get install -y python3 python3-pip

# set working directory
WORKDIR /app

# copy requirements and install dependencies
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# copy the rest of the app
COPY . .

# expose the port uvicorn runs on
EXPOSE 8000

# start the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
