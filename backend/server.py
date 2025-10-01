from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Enums
class CTAType(str, Enum):
    internal = "internal"
    external = "external"


# Story Models
class StoryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    image_url: Optional[str] = None
    description: str = Field(..., min_length=1, max_length=500)
    cta_text: str = Field(..., min_length=1, max_length=50)
    cta_url: str = Field(..., min_length=1)
    cta_type: CTAType
    
    @validator('image_url')
    def validate_image_url(cls, v):
        if v and not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError('Image URL must start with http:// or https://')
        return v
    
    @validator('cta_url')
    def validate_cta_url(cls, v, values):
        cta_type = values.get('cta_type')
        if cta_type == CTAType.external:
            if not (v.startswith('http://') or v.startswith('https://')):
                raise ValueError('External CTA URL must start with http:// or https://')
        elif cta_type == CTAType.internal:
            if not v.startswith('/'):
                raise ValueError('Internal CTA URL must start with /')
        return v


class StoryCreate(StoryBase):
    pass


class StoryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    image_url: Optional[str] = None
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    cta_text: Optional[str] = Field(None, min_length=1, max_length=50)
    cta_url: Optional[str] = Field(None, min_length=1)
    cta_type: Optional[CTAType] = None
    
    @validator('image_url')
    def validate_image_url(cls, v):
        if v and not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError('Image URL must start with http:// or https://')
        return v


class Story(StoryBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Helper functions for MongoDB datetime handling
def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data


def parse_from_mongo(item):
    """Convert ISO strings back to datetime objects from MongoDB"""
    if isinstance(item, dict):
        for key, value in item.items():
            if key in ['created_at', 'updated_at'] and isinstance(value, str):
                try:
                    item[key] = datetime.fromisoformat(value)
                except ValueError:
                    pass
    return item


# Story API Routes
@api_router.get("/stories", response_model=List[Story])
async def get_stories():
    """Get all stories ordered by creation date (newest first)"""
    try:
        stories = await db.stories.find().sort("created_at", -1).to_list(length=None)
        return [Story(**parse_from_mongo(story)) for story in stories]
    except Exception as e:
        logger.error(f"Error fetching stories: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch stories")


@api_router.get("/stories/{story_id}", response_model=Story)
async def get_story(story_id: str):
    """Get a specific story by ID"""
    try:
        story = await db.stories.find_one({"id": story_id})
        if not story:
            raise HTTPException(status_code=404, detail="Story not found")
        return Story(**parse_from_mongo(story))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching story {story_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch story")


@api_router.post("/stories", response_model=Story)
async def create_story(story_data: StoryCreate):
    """Create a new story"""
    try:
        story = Story(**story_data.dict())
        story_dict = prepare_for_mongo(story.dict())
        await db.stories.insert_one(story_dict)
        return story
    except Exception as e:
        logger.error(f"Error creating story: {e}")
        raise HTTPException(status_code=500, detail="Failed to create story")


@api_router.put("/stories/{story_id}", response_model=Story)
async def update_story(story_id: str, story_update: StoryUpdate):
    """Update an existing story"""
    try:
        # Check if story exists
        existing_story = await db.stories.find_one({"id": story_id})
        if not existing_story:
            raise HTTPException(status_code=404, detail="Story not found")
        
        # Prepare update data
        update_data = {k: v for k, v in story_update.dict().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="No valid fields to update")
        
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        
        # Perform update
        result = await db.stories.update_one(
            {"id": story_id}, 
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=400, detail="No changes made")
        
        # Return updated story
        updated_story = await db.stories.find_one({"id": story_id})
        return Story(**parse_from_mongo(updated_story))
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating story {story_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update story")


@api_router.delete("/stories/{story_id}")
async def delete_story(story_id: str):
    """Delete a story"""
    try:
        result = await db.stories.delete_one({"id": story_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Story not found")
        return {"message": "Story deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting story {story_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete story")


# Legacy routes (keep for backwards compatibility)
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

@api_router.get("/")
async def root():
    return {"message": "Dynamic Stories API is running!"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    status_dict = prepare_for_mongo(status_obj.dict())
    _ = await db.status_checks.insert_one(status_dict)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**parse_from_mongo(status_check)) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()