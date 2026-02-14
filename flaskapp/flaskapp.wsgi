import sys
import os
sys.path.insert(0, '/var/www/html/flaskapp')

from flaskapp import app, init_db

init_db()
application = app

