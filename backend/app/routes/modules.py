from flask import Blueprint, jsonify
from ..utils.auth import login_required
modules_bp = Blueprint('modules', __name__)
@modules_bp.get('/modules/<name>')
@login_required
def module_placeholder(user, name):
    allowed = {'leave','performance','recruitment','directory'}
    if name not in allowed: return jsonify({'error':'Unknown module'}), 404
    labels = {'leave':'Leave Management','performance':'Performance Reviews','recruitment':'Recruitment','directory':'Employee Directory'}
    return jsonify({'module': labels[name], 'status':'PLANNED', 'message':'This module is represented in the HRIS prototype but is not part of the Problem 2 implementation.'})
