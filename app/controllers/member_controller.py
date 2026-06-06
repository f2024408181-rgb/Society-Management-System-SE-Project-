from flask import Blueprint, render_template, request, redirect, session
from ..models.member_model import (
    add_member, find_by_student_id, find_by_society, 
    delete_member, update_member, get_members_count_by_society,
    get_all_members
)

member_bp = Blueprint("member", __name__)

SOCIETIES = [
    "UMT IEEE",
    "UMT ACM",
    "UMT CSS",
    "UMT IEEE-WIE",
    "UMT Robotics",
    "UMT Cybersecurity"
]

POSITIONS = [
    "Volunteer",
    "President",
    "Vice President",
    "Vice President Female",
    "Treasurer",
    "General Secretary",
    "Media Secretary"
]

@member_bp.route("/home", methods=["GET", "POST"])
def home():
    if "user" not in session:
        return redirect("/")

    results = []
    message = ""
    edit_member = None
    last_search_type = None
    last_search_value = None

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            data = (
                request.form["first_name"],
                request.form["last_name"],
                request.form["gender"],
                request.form["student_id"],
                request.form["society"],
                request.form["date_joined"],
                request.form["position"]
            )
            try:
                add_member(data)
                message = "Member added successfully!"
            except Exception as e:
                message = f"Failed to add member: {str(e)}"

        elif action == "find_id":
            student_id = request.form["student_id"]
            results = find_by_student_id(student_id)
            last_search_type = "id"
            last_search_value = student_id

        elif action == "find_society":
            society = request.form["society"]
            results = find_by_society(society)
            last_search_type = "society"
            last_search_value = society

        elif action == "delete":
            student_id = request.form["student_id"]
            last_search_type = request.form.get("last_search_type")
            last_search_value = request.form.get("last_search_value")
            
            try:
                if delete_member(student_id):
                    message = f"Member with Student ID {student_id} deleted successfully!"
                    
                    if last_search_type == "society" and last_search_value:
                        results = find_by_society(last_search_value)
                    elif last_search_type == "id" and last_search_value:
                        results = find_by_student_id(last_search_value)
                else:
                    message = f"No member found with Student ID {student_id}"
            except Exception as e:
                message = f"Failed to delete member: {str(e)}"

        elif action == "edit":
            student_id = request.form["student_id"]
            last_search_type = request.form.get("last_search_type")
            last_search_value = request.form.get("last_search_value")
            
            member_data = find_by_student_id(student_id)
            if member_data:
                edit_member = member_data[0]
                
                if last_search_type == "society" and last_search_value:
                    results = find_by_society(last_search_value)
                elif last_search_type == "id" and last_search_value:
                    results = find_by_student_id(last_search_value)
            else:
                message = f"No member found with Student ID {student_id}"

        elif action == "update":
            student_id = request.form["student_id"]
            last_search_type = request.form.get("last_search_type")
            last_search_value = request.form.get("last_search_value")
            
            data = (
                request.form["first_name"],
                request.form["last_name"],
                request.form["gender"],
                request.form["society"],
                request.form["date_joined"],
                request.form["position"]
            )
            try:
                if update_member(student_id, data):
                    message = f"Member with Student ID {student_id} updated successfully!"
                    
                    if last_search_type == "society" and last_search_value:
                        results = find_by_society(last_search_value)
                    elif last_search_type == "id" and last_search_value:
                        results = find_by_student_id(last_search_value)
                else:
                    message = f"No member found with Student ID {student_id}"
            except Exception as e:
                message = f"Failed to update member: {str(e)}"

    return render_template(
        "home.html",
        societies=SOCIETIES,
        positions=POSITIONS,
        results=results,
        message=message,
        edit_member=edit_member,
        last_search_type=last_search_type,
        last_search_value=last_search_value
    )

@member_bp.route("/analytics", methods=["GET"])
def analytics():
    """Separate analytics page with charts and statistics"""
    if "user" not in session:
        return redirect("/")
    
    # Get chart data
    chart_data = get_members_count_by_society()
    
    # Get total member count
    all_members = get_all_members()
    total_members = len(all_members)
    
    # Calculate position distribution
    position_counts = {}
    for member in all_members:
        position = member[7]  # Position is at index 7
        position_counts[position] = position_counts.get(position, 0) + 1
    
    # Calculate gender distribution
    gender_counts = {}
    for member in all_members:
        gender = member[3]  # Gender is at index 3
        gender_counts[gender] = gender_counts.get(gender, 0) + 1
    
    return render_template(
        "analytics.html",
        chart_data=chart_data,
        total_members=total_members,
        position_counts=position_counts,
        gender_counts=gender_counts,
        societies=SOCIETIES,
        positions=POSITIONS
    )
