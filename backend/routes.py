from . import app
import os
import json
import pymongo
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401
from pymongo import MongoClient
from bson import json_util
from pymongo.errors import OperationFailure
from pymongo.results import InsertOneResult
from bson.objectid import ObjectId
import sys
import dotenv

dotenv.load_dotenv()

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "songs.json")
songs_list: list = json.load(open(json_url))

# client = MongoClient(
#     f"mongodb://{app.config['MONGO_USERNAME']}:{app.config['MONGO_PASSWORD']}@localhost")
mongodb_service = os.environ.get("MONGODB_SERVICE")
mongodb_username = os.environ.get("MONGODB_USERNAME")
mongodb_password = os.environ.get("MONGODB_PASSWORD")
mongodb_port = os.environ.get("MONGODB_PORT")

print(f"The value of MONGODB_SERVICE is: {mongodb_service}")

if mongodb_service == None:
    app.logger.error("Missing MongoDB server in the MONGODB_SERVICE variable")
    # abort(500, 'Missing MongoDB server in the MONGODB_SERVICE variable')
    sys.exit(1)

if mongodb_username and mongodb_password:
    url = f"mongodb://{mongodb_username}:{mongodb_password}@{mongodb_service}"
    # url = f"mongodb+srv://{mongodb_username}:{mongodb_password}@{mongodb_service}"
else:
    url = f"mongodb://{mongodb_service}"
    # url = f"mongodb+srv://{mongodb_service}"


print(f"connecting to url: {url}")

try:
    client = MongoClient(url)
    print("MongoDB connect successfully!")
except OperationFailure as e:
    app.logger.error(f"Authentication error: {str(e)}")

db = client.songs
db.songs.drop()
db.songs.insert_many(songs_list)


def parse_json(data):
    return json.loads(json_util.dumps(data))


######################################################################
# INSERT CODE HERE
######################################################################

# docker run -d --name mongodb-test -e MONGO_INITDB_ROOT_USERNAME=user -e MONGO_INITDB_ROOT_PASSWORD=password -e MONGO_INITDB_DATABASE=collection mongo


@app.route("/health", methods=["GET"])
def get_health():
    return {"status": "OK"}, 200


@app.get("/count")
def count():
    """return length of data"""
    collection = db.get_collection("songs")
    if collection is not None:
        count = collection.count_documents({})
        return {"count": count}, 200

    return {"message": "Invalid request"}, 500


# Create a Flask route that responds to the GET method for the endpoint /song.
# Create a function called songs to hold the implementation.
# Call the db.songs.find({}) which will return all documents in the database.
# Send the data as a list in the form of {"songs":list of songs} and a return code of HTTP_200_OK back to the caller.
# Ensure the flask server is already running. Run the following curl command to test if the method worked:
@app.get("/song")
def get_all_songs():
    try:
        collection = db.get_collection("songs")
        songs = parse_json(collection.find({}))

        return {"songs": songs}, 200

    except:
        return {"message": "collection not found"}, 404


# Create a Flask route that responds to the GET method for the endpoint /song/<id>.
# Create a function called get_song_by_id(id) to hold the implementation.
# Use the db.songs.find_one({"id": id}) method to find a song by id
# Return a message of {"message": "song with id not found"} with an HTTP code of 404 NOT FOUND if the id is not found.
# Return the song as json with a status of 200 HTTP OK if you find the song in the database
@app.route("/song/<int:id>", methods=["GET"])
def get_song_by_id(id):
    try:
        song = db.get_collection("songs").find_one({"id": int(id)})
        if song:
            return parse_json(song), 200

        return {"message": "song with id not found"}, 404

    except:
        return {"message": "something wrong"}, 500


# Create a Flask route that responds to the POST method for the endpoint /song. Use the methods=["POST"] in your app decorator.
# Create a function called create_song() to hold the implementation.
# You will first extract the song data from the request body and then append it to the data list.
# If a song with the id already exists, send an HTTP code of 302 back to the user with a message of {"Message": "song with id {song['id']} already present"}.
@app.post("/song")
def create_song():
    # get data from the json body
    song_in = request.json

    # if the id is already there, return 30 with the URL for the resource
    try:
        song = db.get_collection("songs").find_one({"id": song_in["id"]})
        if song:
            return {"Message": f"song with id {song_in['id']} already present"}, 302

        insert_id: InsertOneResult = db.get_collection("songs").insert_one(song_in)

        return {"inserted id": parse_json(insert_id.inserted_id)}, 201

    except:
        return {"message": "something wrong"}, 500


# Create a Flask route that responds to the POST method for the endpoint /song/<int:id>. Use the methods=["PUT"] in your app decorator.
# Create a function called update_song(id) to hold the implementation.
# You will first need to extract the song data from the request body.
# You will then find the song in the database using the db.songs.find_one method. If the song exists, you will update it with the incoming request using the db.songs.update_one method.
# If the song does not exist, you will send back a status of 404 with a message of {"message": "song not found"}.
@app.route("/song/<int:id>", methods=["PUT"])
def update_song(id):
    updated_song = request.json
    update_data = {"$set": updated_song}

    try:
        songs = db.get_collection("songs")

        result = songs.update_one({"id": id}, update_data)

        if result.modified_count > 0:
            return parse_json(db.songs.find_one({"id": id})), 201

        return {"message": "song found, but nothing updated"}, 200

    except:
        return {"message": "something wrong"}, 500


# Create a Flask route that responds to the POST method for the endpoint /song/<int:id>. Use the methods=["DELETE"] in your app decorator.
# Create a function called delete_song(id) to hold the implementation.
# You will first extract the id from the URL.
# Next use the db.songs.delete_one method to delete the song from the database.
# Check the deleted_count attribute of the result. If the deleted_count is zero, you will send back a status of 404 with a message of {"message": "song not found"}.
# If the deleted_count is 1, it means the song was succesfully deleted. You will return an empty body with a status of HTTP_204_NO_CONTENT.
@app.route("/song/<int:id>", methods=["DELETE"])
def delete_song(id):
    try:
        result = db.get_collection("songs").delete_one({"id": id})
        if result.deleted_count == 0:
            return {"message": "song not found"}, 404
        else:
            return "", 204
    except:
        return {"message": "something wrong"}, 500
