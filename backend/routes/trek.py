from flask import Blueprint, jsonify
from models.models import db, Trek

trek_bp = Blueprint('trek', __name__)

