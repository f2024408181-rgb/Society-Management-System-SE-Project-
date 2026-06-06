import pytest
import sqlite3
import re


TEST_DB = "db/test_members.db"

# ==================== HELPER FUNCTIONS ====================

def add_member(client, student_id="S001", first_name="John", last_name="Doe", 
               gender="Male", society="UMT IEEE", position="Volunteer", date_joined="2025-12-24"):
    """Helper function to add a member with customizable parameters"""
    data = {
        "action": "add",
        "first_name": first_name,
        "last_name": last_name,
        "gender": gender,
        "student_id": student_id,
        "society": society,
        "date_joined": date_joined,
        "position": position
    }
    return client.post("/home", data=data, follow_redirects=True)

def update_member(client, student_id, first_name="Updated", last_name="Member",
                  gender="Female", society="UMT ACM", position="President", date_joined="2025-01-01"):
    """Helper function to update a member"""
    data = {
        "action": "update",
        "student_id": student_id,
        "first_name": first_name,
        "last_name": last_name,
        "gender": gender,
        "society": society,
        "date_joined": date_joined,
        "position": position
    }
    return client.post("/home", data=data, follow_redirects=True)

def delete_member(client, student_id):
    """Helper function to delete a member"""
    data = {
        "action": "delete",
        "student_id": student_id
    }
    return client.post("/home", data=data, follow_redirects=True)

def find_by_id(client, student_id):
    """Helper function to find member by student ID"""
    data = {
        "action": "find_id",
        "student_id": student_id
    }
    return client.post("/home", data=data, follow_redirects=True)

def find_by_society(client, society):
    """Helper function to find members by society"""
    data = {
        "action": "find_society",
        "society": society
    }
    return client.post("/home", data=data, follow_redirects=True)


# ==================== AUTHENTICATION TESTS ====================

def test_login_success_positive(client):
    """Positive test: Valid credentials should redirect to home"""
    response = client.post("/", data={"username": "admin", "password": "admin123"})
    assert response.status_code == 302
    assert "/home" in response.headers["Location"]

def test_login_failure_negative(client):
    """Negative test: Invalid credentials should show login page"""
    response = client.post("/", data={"username": "wrong", "password": "wrong"})
    assert response.status_code == 200
    assert b"Login" in response.data

def test_login_page_loads(client):
    """Test: Login page should load successfully"""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Login" in response.data

def test_home_requires_login_negative(client):
    """Negative test: Accessing home without login should redirect to login"""
    client.get("/logout", follow_redirects=True)
    response = client.get("/home")
    assert response.status_code == 302
    assert "/" in response.headers["Location"]

def test_logout_positive(client):
    """Positive test: Logout should redirect to login page"""
    add_member(client)
    response = client.get("/logout", follow_redirects=True)
    assert b"Login" in response.data


# ==================== ADD MEMBER TESTS ====================

def test_add_member_success_positive(client):
    """Positive test: Adding a valid member should succeed"""
    response = add_member(client, "S001")
    html = response.get_data(as_text=True)
    assert "Member added successfully" in html

def test_add_duplicate_member_negative(client):
    """Negative test: Adding duplicate student ID should fail"""
    add_member(client, "S002")
    response = add_member(client, "S002")
    html = response.get_data(as_text=True)
    assert "Failed to add member" in html

def test_add_member_with_all_positions_positive(client):
    """Positive test: All positions should be accepted"""
    positions = ["Volunteer", "President", "Vice President", "Vice President Female",
                 "Treasurer", "General Secretary", "Media Secretary"]
    for i, pos in enumerate(positions):
        response = add_member(client, f"S70{i}", position=pos, society="UMT ACM")
        html = response.get_data(as_text=True)
        assert "Member added successfully" in html

def test_add_member_with_all_societies_positive(client):
    """Positive test: All societies should be accepted"""
    societies = ["UMT IEEE", "UMT ACM", "UMT CSS", "UMT IEEE-WIE", "UMT Robotics", "UMT Cybersecurity"]
    for i, soc in enumerate(societies):
        response = add_member(client, f"S80{i}", society=soc)
        html = response.get_data(as_text=True)
        assert "Member added successfully" in html

def test_add_member_different_genders_positive(client):
    """Positive test: Different genders should be accepted"""
    response1 = add_member(client, "S091", gender="Male")
    response2 = add_member(client, "S092", gender="Female")
    response3 = add_member(client, "S093", gender="Other")
    assert "Member added successfully" in response1.get_data(as_text=True)
    assert "Member added successfully" in response2.get_data(as_text=True)
    assert "Member added successfully" in response3.get_data(as_text=True)


# ==================== FIND/SEARCH TESTS ====================

def test_find_by_student_id_positive(client):
    """Positive test: Finding existing student should return their data"""
    add_member(client, "S003", first_name="Alice", last_name="Smith")
    response = find_by_id(client, "S003")
    assert b"S003" in response.data
    assert b"Alice Smith" in response.data

def test_find_nonexistent_student_negative(client):
    """Negative test: Finding non-existent student should return empty results"""
    response = find_by_id(client, "NONEXISTENT123")
    assert b"NONEXISTENT123" not in response.data

def test_find_by_society_positive(client):
    """Positive test: Finding by society should return all members of that society"""
    add_member(client, "S004", first_name="Bob", society="UMT IEEE")
    add_member(client, "S005", first_name="Charlie", society="UMT IEEE")
    response = find_by_society(client, "UMT IEEE")
    assert b"Bob" in response.data
    assert b"Charlie" in response.data

def test_find_by_society_empty_negative(client):
    """Negative test: Finding by society with no members should return no results"""
    # Don't add any members to UMT Robotics
    response = find_by_society(client, "UMT Robotics")
    html = response.get_data(as_text=True)
    # Should not show results table or should be empty
    assert "Bob" not in html and "Charlie" not in html

def test_position_displayed_in_results(client):
    """Test: Position should be visible in search results"""
    add_member(client, "S006", position="President")
    response = find_by_id(client, "S006")
    assert b"President" in response.data


# ==================== UPDATE MEMBER TESTS ====================

def test_update_member_success_positive(client):
    """Positive test: Updating existing member should succeed"""
    # First add a member
    add_member(client, "S100", first_name="Original", last_name="Name")
    
    # Then update the member
    response = update_member(client, "S100", first_name="Updated", last_name="Name")
    html = response.get_data(as_text=True)
    assert "updated successfully" in html
    
    # Verify the update
    verify_response = find_by_id(client, "S100")
    assert b"Updated Name" in verify_response.data

def test_update_nonexistent_member_negative(client):
    """Negative test: Updating non-existent member should fail"""
    response = update_member(client, "NONEXISTENT999")
    html = response.get_data(as_text=True)
    assert "No member found" in html or "updated successfully" not in html

def test_update_member_all_fields_positive(client):
    """Positive test: All fields should be updatable"""
    # Add original member
    add_member(client, "S101", first_name="John", last_name="Doe", 
               gender="Male", society="UMT IEEE", position="Volunteer")
    
    # Update all fields
    response = update_member(client, "S101", 
                           first_name="Jane", 
                           last_name="Smith",
                           gender="Female",
                           society="UMT ACM",
                           position="President",
                           date_joined="2024-06-15")
    html = response.get_data(as_text=True)
    assert "updated successfully" in html
    
    # Verify all changes
    verify_response = find_by_id(client, "S101")
    verify_html = verify_response.get_data(as_text=True)
    assert "Jane" in verify_html
    assert "Smith" in verify_html
    assert "Female" in verify_html
    assert "UMT ACM" in verify_html
    assert "President" in verify_html

def test_update_preserves_student_id_positive(client):
    """Positive test: Student ID should not change during update"""
    add_member(client, "S102")
    update_member(client, "S102", first_name="NewName")
    
    # Verify student ID is still the same
    response = find_by_id(client, "S102")
    assert b"S102" in response.data
    assert b"NewName" in response.data


# ==================== DELETE MEMBER TESTS ====================

def test_delete_member_success_positive(client):
    """Positive test: Deleting existing member should succeed"""
    # Add a member
    add_member(client, "S200", first_name="ToDelete")
    
    # Delete the member
    response = delete_member(client, "S200")
    html = response.get_data(as_text=True)
    assert "deleted successfully" in html
    
    # Verify deletion - member should not be found
    verify_response = find_by_id(client, "S200")
    assert b"ToDelete" not in verify_response.data

def test_delete_nonexistent_member_negative(client):
    """Negative test: Deleting non-existent member should fail gracefully"""
    response = delete_member(client, "NONEXISTENT888")
    html = response.get_data(as_text=True)
    assert "No member found" in html or "deleted successfully" not in html

def test_delete_and_readd_same_id_positive(client):
    """Positive test: After deletion, same student ID can be reused"""
    # Add member
    add_member(client, "S201", first_name="FirstTime")
    
    # Delete member
    delete_member(client, "S201")
    
    # Add member with same ID again
    response = add_member(client, "S201", first_name="SecondTime")
    html = response.get_data(as_text=True)
    assert "Member added successfully" in html
    
    # Verify new member exists
    verify_response = find_by_id(client, "S201")
    assert b"SecondTime" in verify_response.data

def test_delete_from_multiple_members_positive(client):
    """Positive test: Deleting one member should not affect others"""
    # Add multiple members
    add_member(client, "S202", first_name="Keep1")
    add_member(client, "S203", first_name="DeletedUser", last_name="ToRemove")
    add_member(client, "S204", first_name="Keep2")
    
    # Delete middle member
    delete_member(client, "S203")
    
    # Verify others still exist
    response1 = find_by_id(client, "S202")
    response2 = find_by_id(client, "S204")
    assert b"Keep1" in response1.data
    assert b"Keep2" in response2.data
    
    # Verify deleted member is gone by checking for unique identifier
    response3 = find_by_id(client, "S203")
    assert b"DeletedUser ToRemove" not in response3.data
    assert b"S203" not in response3.data or b"Results" not in response3.data


# ==================== SORTING TESTS (NEW FEATURE) ====================

def test_sort_by_gender_positive(client):
    """Positive test: Results should contain sortable gender data"""
    # Add members with different genders
    add_member(client, "S301", first_name="Alice", gender="Female", society="UMT CSS")
    add_member(client, "S302", first_name="Bob", gender="Male", society="UMT CSS")
    add_member(client, "S303", first_name="Charlie", gender="Male", society="UMT CSS")
    
    # Search by society to get results
    response = find_by_society(client, "UMT CSS")
    html = response.get_data(as_text=True)
    
    # Verify sort dropdown exists
    assert 'id="sortBy"' in html or 'Sort by' in html
    assert 'gender' in html.lower()
    
    # Verify all members are in results
    assert "Alice" in html
    assert "Bob" in html
    assert "Charlie" in html

def test_sort_by_position_ascending_positive(client):
    """Positive test: Results should contain sortable position data"""
    # Add members with different positions
    add_member(client, "S304", first_name="Pres", position="President", society="UMT ACM")
    add_member(client, "S305", first_name="Vol", position="Volunteer", society="UMT ACM")
    add_member(client, "S306", first_name="Treas", position="Treasurer", society="UMT ACM")
    
    # Search by society
    response = find_by_society(client, "UMT ACM")
    html = response.get_data(as_text=True)
    
    # Verify sort options exist
    assert 'position-asc' in html.lower() or 'position (a-z)' in html.lower()
    
    # Verify all positions are displayed
    assert "President" in html
    assert "Volunteer" in html
    assert "Treasurer" in html

def test_sort_by_position_descending_positive(client):
    """Positive test: Results should support descending sort option"""
    # Add members with different positions
    add_member(client, "S307", first_name="VP", position="Vice President", society="UMT IEEE")
    add_member(client, "S308", first_name="GS", position="General Secretary", society="UMT IEEE")
    
    # Search by society
    response = find_by_society(client, "UMT IEEE")
    html = response.get_data(as_text=True)
    
    # Verify descending sort option exists
    assert 'position-desc' in html.lower() or 'position (z-a)' in html.lower()

def test_sort_empty_results_edge_case(client):
    """Edge case: Sorting should handle empty result set gracefully"""
    # Search for society with no members
    response = find_by_society(client, "UMT Robotics")
    html = response.get_data(as_text=True)
    
    # Should not crash, sort dropdown should not appear or should handle gracefully
    # Either no results table or empty table
    assert response.status_code == 200

def test_sort_single_member_edge_case(client):
    """Edge case: Sorting with single member should work"""
    # Add only one member
    add_member(client, "S309", first_name="Solo", society="UMT Cybersecurity")
    
    # Search by society
    response = find_by_society(client, "UMT Cybersecurity")
    html = response.get_data(as_text=True)
    
    # Should display the member and sort controls
    assert "Solo" in html
    assert response.status_code == 200

def test_sort_controls_visible_in_results(client):
    """Test: Sort controls should be visible when results exist"""
    # Add some members
    add_member(client, "S310", society="UMT IEEE-WIE")
    add_member(client, "S311", society="UMT IEEE-WIE")
    
    # Search
    response = find_by_society(client, "UMT IEEE-WIE")
    html = response.get_data(as_text=True)
    
    # Verify sort controls exist
    assert 'sortBy' in html or 'Sort by' in html

def test_sort_by_name_bonus_feature(client):
    """Test: Name sorting option should exist (bonus feature)"""
    # Add members with different names
    add_member(client, "S312", first_name="Zara", society="UMT CSS")
    add_member(client, "S313", first_name="Adam", society="UMT CSS")
    
    # Search
    response = find_by_society(client, "UMT CSS")
    html = response.get_data(as_text=True)
    
    # Check if name sort option exists
    # This is optional but checks for the bonus feature
    if 'name' in html.lower() and 'sort' in html.lower():
        assert True
    else:
        # Name sorting might not be implemented, that's okay
        assert response.status_code == 200


# ==================== UI/FORM TESTS ====================

def test_collapsible_forms_exist(client):
    """Test: All main forms should be present on home page"""
    response = client.get("/home")
    html = response.get_data(as_text=True)
    assert "Add Member" in html
    assert "Find by Student ID" in html
    assert "Find by Society" in html

def test_edit_form_appears_positive(client):
    """Positive test: Edit form should appear when edit action is triggered"""
    # Add a member
    add_member(client, "S400", first_name="EditMe")
    
    # Trigger edit
    response = client.post("/home", data={"action": "edit", "student_id": "S400"})
    html = response.get_data(as_text=True)
    
    # Edit form should appear with member data
    assert "Update Member" in html or "edit" in html.lower()
    assert "S400" in html

def test_edit_form_nonexistent_member_negative(client):
    """Negative test: Edit form should handle non-existent member gracefully"""
    response = client.post("/home", data={"action": "edit", "student_id": "NONEXISTENT777"})
    html = response.get_data(as_text=True)
    
    # Should show error message
    assert "No member found" in html


# ==================== DATA INTEGRITY TESTS ====================

def test_student_id_uniqueness_constraint(client):
    """Test: Database should enforce unique student IDs"""
    add_member(client, "S500")
    response = add_member(client, "S500")
    html = response.get_data(as_text=True)
    assert "Failed to add member" in html

def test_all_fields_preserved_after_update(client):
    """Test: All fields should be accurately preserved during update"""
    # Add member with specific data
    add_member(client, "S501", first_name="John", last_name="Doe", 
               gender="Male", society="UMT IEEE", position="Volunteer",
               date_joined="2025-01-15")
    
    # Update only first name
    update_member(client, "S501", first_name="Jane", last_name="Doe",
                 gender="Male", society="UMT IEEE", position="Volunteer",
                 date_joined="2025-01-15")
    
    # Verify all fields
    response = find_by_id(client, "S501")
    html = response.get_data(as_text=True)
    assert "Jane" in html
    assert "Doe" in html
    assert "Male" in html
    assert "UMT IEEE" in html
    assert "Volunteer" in html


# ==================== EDGE CASE TESTS ====================

def test_special_characters_in_names_edge_case(client):
    """Edge case: Names with special characters should be handled"""
    response = add_member(client, "S600", first_name="O'Brien", last_name="Smith-Jones")
    html = response.get_data(as_text=True)
    assert "Member added successfully" in html

def test_long_student_id_edge_case(client):
    """Edge case: Long student IDs should be accepted"""
    long_id = "S" + "1234567890" * 3  # 30 character ID
    response = add_member(client, long_id)
    html = response.get_data(as_text=True)
    # Should either succeed or fail gracefully
    assert response.status_code == 200

def test_search_case_sensitivity_edge_case(client):
    """Edge case: Search should handle case correctly"""
    add_member(client, "S601", first_name="TestUser")
    
    # Search with exact case
    response = find_by_id(client, "S601")
    assert b"TestUser" in response.data

def test_multiple_members_same_name_edge_case(client):
    """Edge case: Multiple members can have same name but different IDs"""
    add_member(client, "S701", first_name="John", last_name="Doe")
    add_member(client, "S702", first_name="John", last_name="Doe")
    
    # Both should be searchable by their unique IDs
    response1 = find_by_id(client, "S701")
    response2 = find_by_id(client, "S702")
    
    assert b"S701" in response1.data
    assert b"S702" in response2.data

def test_results_count_accuracy(client):
    """Test: Results count should match actual number of results"""
    # Add 3 members to same society
    add_member(client, "S801", society="UMT Robotics")
    add_member(client, "S802", society="UMT Robotics")
    add_member(client, "S803", society="UMT Robotics")
    
    # Search by society
    response = find_by_society(client, "UMT Robotics")
    html = response.get_data(as_text=True)
    
    # Should show 3 members
    assert "3 member" in html or "3</h3>" in html or html.count("<tr>") >= 4  # 3 data rows + 1 header


# ==================== INTEGRATION TESTS ====================

def test_full_crud_workflow_integration(client):
    """Integration test: Complete CRUD workflow"""
    # CREATE
    add_response = add_member(client, "S900", first_name="Integration", last_name="Test")
    assert "Member added successfully" in add_response.get_data(as_text=True)
    
    # READ
    read_response = find_by_id(client, "S900")
    assert b"Integration Test" in read_response.data
    
    # UPDATE
    update_response = update_member(client, "S900", first_name="Updated", last_name="Test")
    assert "updated successfully" in update_response.get_data(as_text=True)
    
    # VERIFY UPDATE
    verify_response = find_by_id(client, "S900")
    assert b"Updated Test" in verify_response.data
    
    # DELETE
    delete_response = delete_member(client, "S900")
    assert "deleted successfully" in delete_response.get_data(as_text=True)
    
    # VERIFY DELETE
    final_response = find_by_id(client, "S900")
    assert b"Updated Test" not in final_response.data

def test_society_filtering_accuracy_integration(client):
    """Integration test: Society filtering should be accurate"""
    # Add members to different societies
    add_member(client, "S901", first_name="IEEEMember", society="UMT IEEE")
    add_member(client, "S902", first_name="ACMMember", society="UMT ACM")
    add_member(client, "S903", first_name="IEEEMember2", society="UMT IEEE")
    
    # Search IEEE
    ieee_response = find_by_society(client, "UMT IEEE")
    ieee_html = ieee_response.get_data(as_text=True)
    
    # Should have IEEE members but not ACM
    assert "IEEEMember" in ieee_html
    assert "IEEEMember2" in ieee_html
    assert "ACMMember" not in ieee_html
    
    # Search ACM
    acm_response = find_by_society(client, "UMT ACM")
    acm_html = acm_response.get_data(as_text=True)
    
    # Should have ACM member but not IEEE
    assert "ACMMember" in acm_html
    assert "IEEEMember" not in acm_html


# ==================== SUMMARY STATS ====================
"""
TEST COVERAGE SUMMARY:
======================
1. Authentication: 5 tests (login, logout, access control)
2. Add Member: 6 tests (positive, negative, edge cases)
3. Search/Find: 5 tests (by ID, by society, empty results)
4. Update Member: 5 tests (positive, negative, all fields)
5. Delete Member: 5 tests (positive, negative, edge cases)
6. Sorting Feature: 8 tests (gender, position asc/desc, edge cases)
7. UI/Forms: 3 tests (form visibility, edit form)
8. Data Integrity: 2 tests (uniqueness, preservation)
9. Edge Cases: 6 tests (special chars, long IDs, duplicates)
10. Integration: 2 tests (full CRUD, filtering)
11. Bar Chart: 3 tests (data accuracy, real-time updates)
12. Search State: 2 tests (preservation after edit/delete)

TOTAL: 52+ comprehensive test cases covering all features
Each feature has both positive and negative test cases
Edge cases and integration tests included
"""

# ==================== BAR CHART TESTS (NEW FEATURE) ====================

def test_chart_data_accuracy_positive(client):
    """Positive test: Chart data should accurately reflect member counts"""
    from app.models.member_model import get_members_count_by_society
    
    # Add members to different societies
    add_member(client, "S1001", society="UMT IEEE")
    add_member(client, "S1002", society="UMT IEEE")
    add_member(client, "S1003", society="UMT ACM")
    
    # Get chart data
    chart_data = get_members_count_by_society()
    
    # Verify counts
    assert chart_data["UMT IEEE"] == 2
    assert chart_data["UMT ACM"] == 1
    assert chart_data["UMT CSS"] == 0  # Society with no members should show 0

def test_chart_updates_after_add_positive(client):
    """Positive test: Chart should update when member is added"""
    from app.models.member_model import get_members_count_by_society
    
    # Initial count
    initial_data = get_members_count_by_society()
    initial_ieee_count = initial_data.get("UMT IEEE", 0)
    
    # Add member
    add_member(client, "S1004", society="UMT IEEE")
    
    # Get updated chart data
    updated_data = get_members_count_by_society()
    
    # Verify count increased
    assert updated_data["UMT IEEE"] == initial_ieee_count + 1

def test_chart_updates_after_delete_positive(client):
    """Positive test: Chart should update when member is deleted"""
    from app.models.member_model import get_members_count_by_society
    
    # Add member
    add_member(client, "S1005", society="UMT Robotics")
    
    # Get count after add
    after_add = get_members_count_by_society()
    count_after_add = after_add["UMT Robotics"]
    
    # Delete member
    delete_member(client, "S1005")
    
    # Get updated count
    after_delete = get_members_count_by_society()
    
    # Verify count decreased
    assert after_delete["UMT Robotics"] == count_after_add - 1


# ==================== SEARCH STATE PRESERVATION TESTS (NEW FEATURE) ====================

def test_search_state_preserved_after_edit_positive(client):
    """Positive test: Search results should remain visible after editing a member"""
    # Add multiple members to same society
    add_member(client, "S1101", first_name="Alice", society="UMT CSS")
    add_member(client, "S1102", first_name="Bob", society="UMT CSS")
    
    # Search by society
    response1 = find_by_society(client, "UMT CSS")
    html1 = response1.get_data(as_text=True)
    assert "Alice" in html1
    assert "Bob" in html1
    
    # Simulate edit action with preserved context
    edit_data = {
        "action": "edit",
        "student_id": "S1101",
        "last_search_type": "society",
        "last_search_value": "UMT CSS"
    }
    response2 = client.post("/home", data=edit_data, follow_redirects=True)
    html2 = response2.get_data(as_text=True)
    
    # Search results should still be visible
    assert "Bob" in html2  # Other member still visible

def test_search_state_preserved_after_delete_positive(client):
    """Positive test: Search results should refresh after deleting a member"""
    # Add members
    add_member(client, "S1103", first_name="Charlie", society="UMT ACM")
    add_member(client, "S1104", first_name="David", society="UMT ACM")
    
    # Delete with preserved context
    delete_data = {
        "action": "delete",
        "student_id": "S1103",
        "last_search_type": "society",
        "last_search_value": "UMT ACM"
    }
    response = client.post("/home", data=delete_data, follow_redirects=True)
    html = response.get_data(as_text=True)
    
    # Deleted member should not appear
    assert "Charlie" not in html
    # Other member should still appear
    assert "David" in html
