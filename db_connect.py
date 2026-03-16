import mysql.connector

def get_connection():
    return msql.connector.connect(
        host='localhost',
        user='root',
        password='informatics',
        database='vehicle_service'
    )