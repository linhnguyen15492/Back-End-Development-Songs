# coding-project-template

run the following command to run the flask server in development mode

```bash
MONGODB_SERVICE=localhost MONGODB_USERNAME=root MONGODB_PASSWORD=password flask --app app run --debugger --reload

# Since your main application is in a file called app.py, you don't have to specify it. The following command has the same result:
MONGODB_SERVICE=localhost MONGODB_USERNAME=root MONGODB_PASSWORD=password flask run --reload --debugger


# You should see the flask server running with the following output in the terminal:
$ (backend-songs-venv) theia:private-get-songs$ MONGODB_SERVICE=127.0.0.1 MONGODB_USERNAME=root MONGODB_PASSWORD=NDQwMC1jYXB0YWlu flask run --reload --debugger
 * Environment: production
   WARNING: This is a development server. Do not use it in a production deployment.
   Use a production WSGI server instead.
 * Debug mode: off
The value of MONGODB_SERVICE is: 127.0.0.1
connecting to url: mongodb://root:NDQwMC1jYXB0YWlu@127.0.0.1
 * Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)
 * Restarting with stat
 * Debugger is active!
```
