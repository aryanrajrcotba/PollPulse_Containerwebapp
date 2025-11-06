# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /usr/src/app

# Copy the application folder into the container at /usr/src/app
COPY ./app .

# Install any needed packages specified in requirements.txt
# For this simple app, we just need Flask.
RUN pip install --no-cache-dir Flask

# Make port 5000 available to the world outside this container
EXPOSE 5000

# Define environment variables
# FLASK_APP is necessary to tell Flask where our application is
# FLASK_RUN_HOST allows the app to be accessible from outside the container
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

# Initialize the database when the container is built
# This will create the database.db file inside the image
RUN flask --app app init-db

# Run app.py when the container launches
# The command "flask run" will start the development server
CMD ["flask", "run"]