#!/usr/bin/env python3
import asyncio
import motor.asyncio
import bcrypt
import uuid
from datetime import datetime, timezone, timedelta
import random
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "lms_analytics")

client = motor.asyncio.AsyncIOMotorClient(MONGO_URL)
database = client[DB_NAME]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def create_demo_users():
    """Create demo admin and user accounts"""
    
    # Clear existing users
    await database.users.delete_many({})
    
    # Create admin user
    admin_user = {
        "_id": str(uuid.uuid4()),
        "username": "admin",
        "email": "admin@demo.com",
        "password_hash": hash_password("password"),
        "role": "admin",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Create regular user
    regular_user = {
        "_id": str(uuid.uuid4()),
        "username": "user",
        "email": "user@demo.com",
        "password_hash": hash_password("password"),
        "role": "user",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await database.users.insert_many([admin_user, regular_user])
    print("✅ Created demo users:")
    print("  Admin: admin@demo.com / password")
    print("  User: user@demo.com / password")
    
    return admin_user["_id"], regular_user["_id"]

async def create_sample_lms_data(admin_user_id: str, regular_user_id: str):
    """Create comprehensive sample LMS data"""
    
    # Clear existing LMS data
    await database.lms_activities.delete_many({})
    
    # Define data parameters
    technologies = [
        "Python", "Java", "JavaScript", "React", "Node.js", "C++", "C#", "Ruby", "Swift", "Kotlin",
        "SQL", "MongoDB", "PostgreSQL", "MySQL", "Redis", "Elasticsearch",
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "DevOps", "Machine Learning", "Data Science"
    ]
    
    completion_statuses = ["Completed", "In Progress", "Not Started"]
    devices = ["Desktop", "Mobile", "Tablet"]
    countries = ["USA", "India", "Germany", "Canada", "UK", "France", "Australia", "Brazil", "Japan", "China"]
    
    activities = []
    
    # Generate data for multiple users (including our demo users)
    user_ids = [regular_user_id] + [f"U{i}" for i in range(50)]  # 51 total users
    
    # Generate activities over the last 12 months
    start_date = datetime.now(timezone.utc) - timedelta(days=365)
    
    for user_id in user_ids:
        # Each user has 10-30 activities
        num_activities = random.randint(10, 30)
        
        for _ in range(num_activities):
            # Random date in the past year
            days_ago = random.randint(0, 365)
            access_date = start_date + timedelta(days=days_ago)
            
            # Random technology with some bias towards popular ones
            tech_weights = [3 if tech in ["Python", "JavaScript", "React", "Java", "SQL"] else 1 for tech in technologies]
            techno = random.choices(technologies, weights=tech_weights)[0]
            
            # Completion status with realistic distribution
            completion_status = random.choices(
                completion_statuses, 
                weights=[40, 35, 25]  # More completed/in-progress than not started
            )[0]
            
            # Time spent based on completion status
            if completion_status == "Completed":
                time_spent = random.randint(30, 180)  # 30 minutes to 3 hours
            elif completion_status == "In Progress":
                time_spent = random.randint(15, 120)  # 15 minutes to 2 hours
            else:  # Not Started
                time_spent = random.randint(0, 30)    # 0 to 30 minutes
            
            activity = {
                "_id": str(uuid.uuid4()),
                "user_id": user_id,
                "techno": techno,
                "access_date": access_date.isoformat(),
                "completion_status": completion_status,
                "time_spent": time_spent,
                "device": random.choice(devices),
                "country": random.choice(countries),
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            
            activities.append(activity)
    
    # Add some extra activities for popular courses to make analytics more interesting
    popular_courses = ["Python", "JavaScript", "React", "Machine Learning", "Data Science"]
    for course in popular_courses:
        for _ in range(20):  # 20 extra activities per popular course
            user_id = random.choice(user_ids)
            days_ago = random.randint(0, 90)  # More recent for popular courses
            access_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
            
            activity = {
                "_id": str(uuid.uuid4()),
                "user_id": user_id,
                "techno": course,
                "access_date": access_date.isoformat(),
                "completion_status": random.choices(completion_statuses, weights=[50, 30, 20])[0],
                "time_spent": random.randint(45, 200),
                "device": random.choice(devices),
                "country": random.choice(countries),
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            
            activities.append(activity)
    
    # Insert all activities
    if activities:
        await database.lms_activities.insert_many(activities)
    
    print(f"✅ Created {len(activities)} sample LMS activities")
    print(f"📊 Data includes:")
    print(f"  - {len(user_ids)} users")
    print(f"  - {len(technologies)} different technologies")
    print(f"  - Activities spanning 12 months")
    print(f"  - Realistic completion rates and time spent")
    
    # Display some statistics
    completed_count = sum(1 for a in activities if a["completion_status"] == "Completed")
    total_time = sum(a["time_spent"] for a in activities)
    
    print(f"\n📈 Sample Analytics:")
    print(f"  - Completion Rate: {(completed_count / len(activities) * 100):.1f}%")
    print(f"  - Total Learning Time: {total_time:,} minutes ({total_time/60:.1f} hours)")
    print(f"  - Average Time per Activity: {total_time/len(activities):.1f} minutes")

async def main():
    """Main function to create all demo data"""
    print("🚀 Creating LMS Analytics Demo Data...")
    
    try:
        # Create users
        admin_user_id, regular_user_id = await create_demo_users()
        
        # Create sample LMS data
        await create_sample_lms_data(admin_user_id, regular_user_id)
        
        print("\n✅ Demo data creation completed successfully!")
        print("\n🔑 You can now login with:")
        print("  👨‍💼 Admin: admin@demo.com / password (sees all data)")
        print("  👤 User: user@demo.com / password (sees personal data)")
        
    except Exception as e:
        print(f"❌ Error creating demo data: {e}")
        
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(main())