from fastapi import FastAPI, HTTPException, Query
from services.database import *
from datetime import date, datetime, time

app = FastAPI(title = 'Welcome to your personal agenda! ')

create_tables()

#register new user
@app.post('/users/new-user')
def new_user(username, email, password):
    try:
        create_user(username, email, password)
        return {f'User created successfully. Please log in.'}
    except Exception as e:
        raise HTTPException(status_code = 400)

#change password
@app.patch('/users/change-password')
def update_password(username: str, email: str = None, password: str = None):
    try:
        change_password(username, email, password)
        return {'message': f'User {username} updated successfully.'}
    except Exception as e:
        raise HTTPException(status_code = 400)

#delete user
@app.delete('/users/delete-account')
def remove_user(username: str, password: str):
    try:
        delete_user(username, password)
        return {'message': f'User {username} deleted successfully. We hope you come back soon...'}
    except Exception as e:
        raise HTTPException(status_code = 400)
    
#create new task
@app.post('/tasks/new-task')
def add_task(username: str, name: str, description: str, date: str, time: str, status: bool):
    try:
        date = datetime.strptime(date, "%d/%m/%Y")
        create_task(username, name, description, date, time, status)
        return {'message': f'Task {name} created successfully.'}
    except Exception as e:
        raise HTTPException(status_code = 400)
    except ValueError:
        raise HTTPException(status_code = 422, detail = 'Invalid date format. Please use DD/MM/YYYY.')
    
#list a user's tasks
@app.get('/tasks/my-tasks')
def get_tasks(username: str):
    try:
        tasks = list_tasks(username)
        return tasks
    except Exception as e:
        raise HTTPException(status_code = 400)
    
#delete a specific task
@app.delete('/tasks/delete-task')
def remove_task(username: str, task_id: int):
    try:
        delete_task(username, task_id)
        return {'message': f'Task {task_id} deleted successfully.'}
    except Exception as e:
        raise HTTPException(status_code = 400)
