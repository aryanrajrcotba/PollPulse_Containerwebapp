# 📊 PollPulse: A Containerized Polling App

PollPulse is a simple, database-backed web application for creating and voting on polls. This project was built to demonstrate proficiency with Linux, Python (Flask), and containerization technologies (Podman).

## Project Overview

The application is built with the Flask micro-framework and uses SQLite as its database. It allows users to:
- Create new polls with multiple options.
- View a list of all active polls.
- Vote on any option.
- See the updated vote counts in real-time.

## How to Build and Run with Podman

These instructions assume you have Podman installed on your Linux system.

### 1. Build the Container Image

Navigate to the `PollPulse` root directory (the one containing the `Containerfile`) and run the build command. We will tag the image as `pollpulse-app`.

```bash
podman build -t pollpulse-app .