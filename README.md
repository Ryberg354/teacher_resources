## Teacher Resources

## DESCRIPTION

A tool to help teachers keep track of their classroom resources.

## Setup

1. Clone the repository and enter the project folder:

   ```bash
   git clone https://github.com/Ryberg354/teacher_resources.git
   cd teacher_resources
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # macOS / Linux
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set up your `.env` file (see **Environment variables** section below).

5. Run the application:

   ```bash
   flask run
   ```

## Environment variables

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and adjust values if needed. By default this project uses a local SQLite database:

   ```env
   DATABASE_URL=sqlite:///dev.db
   ```

3. Save the file. Do not commit `.env` to Git; it is ignored by `.gitignore`.


## Database migrations

This project uses Flask-Migrate to manage database schema changes.

From the project root, with your virtualenv activated:

1. (First time only) Initialize migrations:

   ```bash
   flask db init
   ```

2. Whenever you change models, generate a new migration:

   ```bash
   flask db migrate -m "Describe your change"
   ```

3. Apply migrations to the development database:

   ```bash
   flask db upgrade
   ```