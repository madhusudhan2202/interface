from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import motor.asyncio
import os
import jwt
from datetime import datetime, timedelta, timezone
import bcrypt
import uuid
import pandas as pd
import io
import json
from collections import defaultdict, Counter
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="LMS Analytics Dashboard", version="1.0.0")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "lms_analytics")

client = motor.asyncio.AsyncIOMotorClient(MONGO_URL)
database = client[DB_NAME]

# JWT settings
JWT_SECRET = "lms-analytics-secret-key-2024"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

security = HTTPBearer()

# Pydantic models
class User(BaseModel):
    id: str = Field(alias="_id", default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: str
    password_hash: str
    role: str = "user"  # "admin" or "user"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: str = "user"

class UserLogin(BaseModel):
    email: str
    password: str

class LMSActivity(BaseModel):
    id: str = Field(alias="_id", default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    techno: str
    access_date: datetime
    completion_status: str
    time_spent: int  # in minutes
    device: str
    country: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Token(BaseModel):
    access_token: str
    token_type: str
    user_role: str
    user_id: str

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].send_text(message)
            except:
                self.disconnect(user_id)

    async def broadcast(self, message: str):
        disconnected = []
        for user_id, connection in self.active_connections.items():
            try:
                await connection.send_text(message)
            except:
                disconnected.append(user_id)
        
        for user_id in disconnected:
            self.disconnect(user_id)

manager = ConnectionManager()

# Utility functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        
        user = await database.users.find_one({"_id": user_id})
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        return User(**user)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

async def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

def parse_excel_date(date_value):
    """Convert Excel serial date to datetime"""
    if isinstance(date_value, (int, float)):
        # Excel date serial number (days since 1900-01-01)
        excel_epoch = datetime(1900, 1, 1, tzinfo=timezone.utc)
        return excel_epoch + timedelta(days=date_value - 2)  # -2 for Excel's leap year bug
    return date_value

# Authentication endpoints
@app.post("/api/register", response_model=Token)
async def register_user(user_data: UserCreate):
    # Check if user exists
    existing_user = await database.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user_dict = {
        "_id": str(uuid.uuid4()),
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "role": user_data.role,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await database.users.insert_one(user_dict)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_dict["_id"], "role": user_dict["role"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_role=user_dict["role"],
        user_id=user_dict["_id"]
    )

@app.post("/api/login", response_model=Token)
async def login_user(user_data: UserLogin):
    user = await database.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["_id"], "role": user["role"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_role=user["role"],
        user_id=user["_id"]
    )

# Data import endpoint
@app.post("/api/import-excel")
async def import_excel_data(file: UploadFile = File(...), current_user: User = Depends(get_admin_user)):
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        # Expected columns: UserID, Techno, AccessDate, CompletionStatus, Time Spent, Device, Country
        required_columns = ['UserID', 'Techno', 'AccessDate', 'CompletionStatus', 'Time Spent', 'Device', 'Country']
        
        activities = []
        for _, row in df.iterrows():
            try:
                # Parse access date (handle Excel serial numbers)
                access_date = parse_excel_date(row['AccessDate'])
                
                activity = {
                    "_id": str(uuid.uuid4()),
                    "user_id": str(row['UserID']),
                    "techno": str(row['Techno']),
                    "access_date": access_date.isoformat(),
                    "completion_status": str(row['CompletionStatus']),
                    "time_spent": int(row['Time Spent']) if pd.notna(row['Time Spent']) else 0,
                    "device": str(row['Device']),
                    "country": str(row['Country']),
                    "created_at": datetime.now(timezone.utc).isoformat()
                }
                activities.append(activity)
            except Exception as e:
                print(f"Error processing row: {e}")
                continue
        
        if activities:
            # Clear existing data
            await database.lms_activities.delete_many({})
            # Insert new data
            await database.lms_activities.insert_many(activities)
            
            # Broadcast update to all connected clients
            await manager.broadcast(json.dumps({"type": "data_updated", "count": len(activities)}))
        
        return {"message": f"Successfully imported {len(activities)} records"}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error importing data: {str(e)}")

# Analytics endpoints
@app.get("/api/analytics/popular-courses")
async def get_popular_courses(current_user: User = Depends(get_current_user)):
    pipeline = []
    
    # If user is not admin, filter by their data only
    if current_user.role != "admin":
        pipeline.append({"$match": {"user_id": current_user.id}})
    
    pipeline.extend([
        {"$group": {"_id": "$techno", "count": {"$sum": 1}, "avg_time": {"$avg": "$time_spent"}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ])
    
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    return [{"course": item["_id"], "enrollments": item["count"], "avg_time": round(item["avg_time"], 2)} for item in result]

@app.get("/api/analytics/completion-rates")
async def get_completion_rates(current_user: User = Depends(get_current_user)):
    pipeline = []
    
    if current_user.role != "admin":
        pipeline.append({"$match": {"user_id": current_user.id}})
    
    pipeline.extend([
        {"$group": {"_id": "$completion_status", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ])
    
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    total = sum(item["count"] for item in result)
    
    return [{"status": item["_id"], "count": item["count"], "percentage": round((item["count"] / total) * 100, 2)} for item in result]

@app.get("/api/analytics/time-analysis")
async def get_time_analysis(current_user: User = Depends(get_current_user)):
    pipeline = []
    
    if current_user.role != "admin":
        pipeline.append({"$match": {"user_id": current_user.id}})
    
    pipeline.extend([
        {"$group": {
            "_id": "$techno",
            "total_time": {"$sum": "$time_spent"},
            "avg_time": {"$avg": "$time_spent"},
            "max_time": {"$max": "$time_spent"},
            "min_time": {"$min": "$time_spent"},
            "user_count": {"$addToSet": "$user_id"}
        }},
        {"$addFields": {"unique_users": {"$size": "$user_count"}}},
        {"$project": {"user_count": 0}},
        {"$sort": {"total_time": -1}}
    ])
    
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    return [{"course": item["_id"], **{k: round(v, 2) if isinstance(v, float) else v for k, v in item.items() if k != "_id"}} for item in result]

@app.get("/api/analytics/device-usage")
async def get_device_usage(current_user: User = Depends(get_current_user)):
    pipeline = []
    
    if current_user.role != "admin":
        pipeline.append({"$match": {"user_id": current_user.id}})
    
    pipeline.extend([
        {"$group": {"_id": "$device", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ])
    
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    total = sum(item["count"] for item in result)
    
    return [{"device": item["_id"], "count": item["count"], "percentage": round((item["count"] / total) * 100, 2)} for item in result]

@app.get("/api/analytics/time-series")
async def get_time_series_data(current_user: User = Depends(get_current_user)):
    pipeline = []
    
    if current_user.role != "admin":
        pipeline.append({"$match": {"user_id": current_user.id}})
    
    pipeline.extend([
        {"$addFields": {"access_date_obj": {"$dateFromString": {"dateString": "$access_date"}}}},
        {"$group": {
            "_id": {
                "year": {"$year": "$access_date_obj"},
                "month": {"$month": "$access_date_obj"}
            },
            "count": {"$sum": 1},
            "total_time": {"$sum": "$time_spent"}
        }},
        {"$sort": {"_id.year": 1, "_id.month": 1}}
    ])
    
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    return [{"year": item["_id"]["year"], "month": item["_id"]["month"], "count": item["count"], "total_time": item["total_time"]} for item in result]

@app.get("/api/analytics/overview")
async def get_analytics_overview(current_user: User = Depends(get_current_user)):
    match_filter = {} if current_user.role == "admin" else {"user_id": current_user.id}
    
    # Total records
    total_activities = await database.lms_activities.count_documents(match_filter)
    
    # Unique users (only for admin)
    unique_users = 0
    if current_user.role == "admin":
        pipeline = [
            {"$match": match_filter},
            {"$group": {"_id": "$user_id"}},
            {"$count": "unique_users"}
        ]
        result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
        unique_users = result[0]["unique_users"] if result else 0
    
    # Unique courses
    pipeline = [
        {"$match": match_filter},
        {"$group": {"_id": "$techno"}},
        {"$count": "unique_courses"}
    ]
    result = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    unique_courses = result[0]["unique_courses"] if result else 0
    
    # Average completion rate
    pipeline = [
        {"$match": match_filter},
        {"$group": {"_id": "$completion_status", "count": {"$sum": 1}}}
    ]
    completion_data = await database.lms_activities.aggregate(pipeline).to_list(length=None)
    completed_count = next((item["count"] for item in completion_data if item["_id"] == "Completed"), 0)
    completion_rate = round((completed_count / total_activities) * 100, 2) if total_activities > 0 else 0
    
    return {
        "total_activities": total_activities,
        "unique_users": unique_users,
        "unique_courses": unique_courses,
        "completion_rate": completion_rate
    }

# WebSocket endpoint
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for now - can be extended for real-time features
            await manager.send_personal_message(f"Echo: {data}", user_id)
    except WebSocketDisconnect:
        manager.disconnect(user_id)

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)