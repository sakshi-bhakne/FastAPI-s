from fastapi import FastAPI
import mysql.connector
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="123",
        database="STUDENT_DB"
    )
    return connection



app = FastAPI()



@app.get("/")
def home():
    return{
        "message":"Welcome to FastAPI"
    }

@app.get("/health")
def health():
    try:
        connection = get_db_connection()
        if connection.is_connected():
            connection.close()
            return{
                  "status":"success",
                  "message":"mysql connected"
                }
    except mysql.connector.Error as error:
         return{
              "status":"error",
              "message":"str(error)"
        }
class Student(BaseModel):
    name: str
    email: str
    course: str

@app.post("/students",status_code=201)
def create_student(student:Student):
    connection = get_db_connection()
    cursor = connection.cursor()

    query ="""
        INSERT INTO students(name,email,course)
        VALUES(%s,%s,%s)
    """

    values = (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query,values)

    connection.commit()

    student_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return{
        "message":"student created successfully",
        "student_id":student_id
    }

@app.get("/students")
def get_students():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT*FROM students"

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return{
        "students":students
    }

@app.get("/students/{student_id}")
def get_student(student_id:int):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students WHERE id = %s"

    cursor.execute(query,(student_id,))

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        raise HTTPException(
           status_code=404,
           detail="student not found"
        )
    return student


@app.put("/students/{student_id}")
def update_student(student_id:int,student:Student):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    query = """
    UPDATE students 
    SET name = %s ,email = %s ,course = %s
    WHERE id = %s
    """

    values =(
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query,values)
    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        ) 
    return{
        "message":"student updated successfully"
    }

class StudentUpdate(BaseModel):
    name:str | None = None
    email:str | None = None
    course:str | None = None

@app.patch("/students/{student_id}")
def patch_student(student_id:int,student:StudentUpdate):
    connection = get_db_connection()
    cursor = connection.cursor()

    #check student exist:
    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="student not found"
        )
    #update name is provided:
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name,student_id)
        )
    #update email if provided:
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email,student_id)
        )
    #update course :
    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course = %s WHERE id = %s",
            (student.course,student_id)
        )
    connection.commit()

    cursor.close()
    connection.close()

    return{
        "message":"student detail updated"
    }

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE from students where id = %s"

    cursor.execute(query, (student_id,))

    connection.commit()
    deleted_rows = cursor.rowcount
    cursor.close()
    connection.close()
    if deleted_rows == 0:
        raise HTTPException (
            status_code=404,
            detail="student not found"
        )
    return{
        "message":"student deleted successfully"
    }