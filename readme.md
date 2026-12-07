# Task API

This is a small API written in Flask to keep track of tasks.

## Prerequisites

To run this app an installation of Docker with the Compose plugin is required.

## Running it

- Copy `.env.example` to `.env` and optionally change settings. The default values are enough for a running app with the Docker setup.

### With Docker

- Run `docker compose up`, this will start a local API reachable on port 8000 and an Azure Blob emulator.

### Without Docker

- Create a virtual environment with `python -m venv .venv` and activate it.
- If the environment from `.env.example` was copied into `.env`, remove the AZURE_BLOB_ENDPOINT variable so the app falls back to local storage and provide valid local paths for `DATABASE_LOCATION` and ``
- Run `flask --app wsgi run --debug --host 127.0.0.1 --port 8000"`

## Authentication

This app does not feature user management and per-user authorization. To add minimal security, you can enable Basic Auth by setting `BASIC_AUTH_ENABLED` to true and provide a username and password in `.env`. This restricts access to all routes except `/api/v1/health`.

## Available endpoints

### Status

- GET /api/v1/health: returns whether or not the API is running OK

### Tasks
- POST /api/v1/tasks: create a new task. Requires a JSON body with a name property and optionally a deadline property, i.e.: `{"name": "test", "deadline": "2026-12-07"}`
- GET /api/v1/tasks: returns all tasks in the database, paginated (default page size 10), filterable via the `search_string` parameter and sortable via the `sort_by` parameter. For example: `/api/v1/tasks?sort_by=name:desc&search_string=test`
- GET /api/v1/tasks/all: return all tasks, unfiltered, unsorted unpaginated.
- PUT /api/v1/tasks/:id: updates a task, requires the tasks ID in the route and a JSON body with values to update, i.e.: `{"name": "New Name", "deadline": null}`
- DELETE /api/v1/tasks/:id: delete a task by ID

### Attachment
  
- POST /api/v1/tasks/:id/attachments: add an attachment to the task with ID in the route. Reads files from a multi-part-form upload.
- GET /api/v1/tasks/:id/attachments/:uuid: Returns the metadata for the attachment with :uuid if it belongs to the task with :id.
- DELETE /api/v1/tasks/:id/attachments/:uuid: Removes the attachment with :uuid if it belongs to the task with :id.
- GET /api/v1/tasks/:id/attachments/:uuid/download: Downloads the contents of the attachment with :uuid if it belongs to the task with :id

## File Storage

This apps features two file storage options, local and Azure Blob. To use the Azure Blob storage set the `AZURE_BLOB_ENDPOINT` in `.env` and provide credentials. If the `AZURE_BLOB_ENDPOINT` variable is missing the app defaults to local file storage.

## Testing

- Create a virtual environment with `python -m venv .venv` and activate it.
- Run: `pytest`.