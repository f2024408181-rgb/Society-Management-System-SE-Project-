import sqlite3
from ..models.db_init import DB_PATH
from contextlib import closing

def get_db():
    """Get database connection with timeout to prevent locking issues"""
    conn = sqlite3.connect(DB_PATH, timeout=10.0)  # 10 second timeout
    conn.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging for better concurrency
    return conn

def add_member(data):
    """Add a new member. Data tuple: (first, last, gender, student_id, society, date_joined, position)"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO members
            VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        conn.commit()

def find_by_student_id(student_id):
    """Find member by student ID"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM members WHERE student_id=?", (student_id,))
        rows = cur.fetchall()
        return rows

def find_by_society(society):
    """Find all members of a specific society"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM members WHERE society_name=?", (society,))
        rows = cur.fetchall()
        return rows

def delete_member(student_id):
    """Delete a member by student_id"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM members WHERE student_id=?", (student_id,))
        deleted_count = cur.rowcount
        conn.commit()
        return deleted_count > 0

def update_member(student_id, data):
    """Update a member's information. Data tuple: (first_name, last_name, gender, society_name, date_joined, position)"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE members 
            SET first_name=?, last_name=?, gender=?, society_name=?, date_joined=?, position=?
            WHERE student_id=?
        """, (*data, student_id))
        updated_count = cur.rowcount
        conn.commit()
        return updated_count > 0

def get_members_count_by_society():
    """Get count of members for each society - for chart visualization"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT society_name, COUNT(*) as count
            FROM members
            GROUP BY society_name
            ORDER BY society_name
        """)
        results = cur.fetchall()
        
        # Format data for chart: {society_name: count}
        chart_data = {row[0]: row[1] for row in results}
        
        # Ensure all societies are represented (even with 0 members)
        all_societies = [
            "UMT IEEE", "UMT ACM", "UMT CSS", 
            "UMT IEEE-WIE", "UMT Robotics", "UMT Cybersecurity"
        ]
        
        for society in all_societies:
            if society not in chart_data:
                chart_data[society] = 0
        
        return chart_data

def get_all_members():
    """Get all members from the database"""
    with closing(get_db()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM members ORDER BY society_name, first_name")
        rows = cur.fetchall()
        return rows
