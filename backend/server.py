from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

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

# Helper to convert ObjectId
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")

# Define Models
class Narrative(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    title: str
    content: str
    category: str  # "elevator_pitch", "positioning", "value_prop"
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class Service(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    name: str
    short_description: str
    full_description: str
    key_features: List[str] = []
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class Product(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    name: str
    description: str
    differentiators: List[str] = []
    use_cases: List[str] = []
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class Client(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    name: str
    industry: str
    logo_url: Optional[str] = None
    use_case_summary: str
    services_provided: List[str] = []
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class EventMessage(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    title: str
    content: str
    priority: str  # "high", "medium", "low"
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class Favorite(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    item_id: str
    item_type: str  # "narrative", "service", "product", "client", "event_message"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class AppSettings(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    welcome_title: str
    welcome_subtitle: str
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# Helper function to convert MongoDB documents
def serialize_doc(doc):
    if doc and "_id" in doc:
        # Convert ObjectId to string for Pydantic
        doc["_id"] = str(doc["_id"])
    return doc

# Routes
@api_router.get("/")
async def root():
    return {"message": "Acuiti Labs Sapphire API"}

# Narratives
@api_router.get("/narratives")
async def get_narratives(category: Optional[str] = None):
    query = {} if not category else {"category": category}
    narratives = await db.narratives.find(query).to_list(1000)
    result = []
    for n in narratives:
        n["id"] = str(n["_id"])
        del n["_id"]
        result.append(n)
    return result

@api_router.get("/narratives/{narrative_id}")
async def get_narrative(narrative_id: str):
    narrative = await db.narratives.find_one({"_id": ObjectId(narrative_id)})
    if not narrative:
        raise HTTPException(status_code=404, detail="Narrative not found")
    narrative["id"] = str(narrative["_id"])
    del narrative["_id"]
    return narrative

@api_router.post("/narratives")
async def create_narrative(narrative: dict):
    result = await db.narratives.insert_one(narrative)
    return {"message": "Narrative created", "id": str(result.inserted_id)}

@api_router.put("/narratives/{narrative_id}")
async def update_narrative(narrative_id: str, narrative: dict):
    narrative.pop("_id", None)
    narrative.pop("id", None)
    result = await db.narratives.update_one(
        {"_id": ObjectId(narrative_id)},
        {"$set": narrative}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Narrative not found")
    return {"message": "Narrative updated"}

@api_router.delete("/narratives/{narrative_id}")
async def delete_narrative(narrative_id: str):
    result = await db.narratives.delete_one({"_id": ObjectId(narrative_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Narrative not found")
    return {"message": "Narrative deleted"}

# Services
@api_router.get("/services", response_model=List[Service])
async def get_services():
    # Fetch all fields for list view (frontend needs full data for cards)
    services = await db.services.find().to_list(1000)
    return [serialize_doc(s) for s in services]

@api_router.get("/services/{service_id}", response_model=Service)
async def get_service(service_id: str):
    service = await db.services.find_one({"_id": ObjectId(service_id)})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return serialize_doc(service)

@api_router.post("/services")
async def create_service(service: dict):
    result = await db.services.insert_one(service)
    return {"message": "Service created", "id": str(result.inserted_id)}

@api_router.put("/services/{service_id}")
async def update_service(service_id: str, service: dict):
    service.pop("_id", None)
    service.pop("id", None)
    result = await db.services.update_one(
        {"_id": ObjectId(service_id)},
        {"$set": service}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Service not found")
    return {"message": "Service updated"}

@api_router.delete("/services/{service_id}")
async def delete_service(service_id: str):
    result = await db.services.delete_one({"_id": ObjectId(service_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Service not found")
    return {"message": "Service deleted"}

# Products
@api_router.get("/products", response_model=List[Product])
async def get_products():
    products = await db.products.find().to_list(1000)
    return [serialize_doc(p) for p in products]

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_doc(product)

@api_router.post("/products")
async def create_product(product: dict):
    result = await db.products.insert_one(product)
    return {"message": "Product created", "id": str(result.inserted_id)}

@api_router.put("/products/{product_id}")
async def update_product(product_id: str, product: dict):
    product.pop("_id", None)
    product.pop("id", None)
    result = await db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": product}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product updated"}

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    result = await db.products.delete_one({"_id": ObjectId(product_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted"}

# Clients
@api_router.get("/clients", response_model=List[Client])
async def get_clients(industry: Optional[str] = None):
    query = {} if not industry else {"industry": industry}
    clients = await db.clients.find(query).to_list(1000)
    return [serialize_doc(c) for c in clients]

@api_router.get("/clients/{client_id}", response_model=Client)
async def get_client(client_id: str):
    client = await db.clients.find_one({"_id": ObjectId(client_id)})
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return serialize_doc(client)

@api_router.post("/clients")
async def create_client(client: dict):
    result = await db.clients.insert_one(client)
    return {"message": "Client created", "id": str(result.inserted_id)}

@api_router.put("/clients/{client_id}")
async def update_client(client_id: str, client: dict):
    client.pop("_id", None)
    client.pop("id", None)
    result = await db.clients.update_one(
        {"_id": ObjectId(client_id)},
        {"$set": client}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Client not found")
    return {"message": "Client updated"}

@api_router.delete("/clients/{client_id}")
async def delete_client(client_id: str):
    result = await db.clients.delete_one({"_id": ObjectId(client_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Client not found")
    return {"message": "Client deleted"}

# Event Messages
@api_router.get("/event-messages", response_model=List[EventMessage])
async def get_event_messages():
    # Create priority mapping for proper sorting (high=3, medium=2, low=1)
    pipeline = [
        {
            "$addFields": {
                "priority_order": {
                    "$switch": {
                        "branches": [
                            {"case": {"$eq": ["$priority", "high"]}, "then": 3},
                            {"case": {"$eq": ["$priority", "medium"]}, "then": 2},
                            {"case": {"$eq": ["$priority", "low"]}, "then": 1}
                        ],
                        "default": 0
                    }
                }
            }
        },
        {"$sort": {"priority_order": -1, "created_at": -1}},
        {"$unset": "priority_order"}
    ]
    
    messages = await db.event_messages.aggregate(pipeline).to_list(1000)
    return [serialize_doc(m) for m in messages]

@api_router.get("/event-messages/{message_id}", response_model=EventMessage)
async def get_event_message(message_id: str):
    message = await db.event_messages.find_one({"_id": ObjectId(message_id)})
    if not message:
        raise HTTPException(status_code=404, detail="Event message not found")
    return serialize_doc(message)

@api_router.post("/event-messages")
async def create_event_message(message: dict):
    result = await db.event_messages.insert_one(message)
    return {"message": "Event message created", "id": str(result.inserted_id)}

@api_router.put("/event-messages/{message_id}")
async def update_event_message(message_id: str, message: dict):
    message.pop("_id", None)
    message.pop("id", None)
    result = await db.event_messages.update_one(
        {"_id": ObjectId(message_id)},
        {"$set": message}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Event message not found")
    return {"message": "Event message updated"}

@api_router.delete("/event-messages/{message_id}")
async def delete_event_message(message_id: str):
    result = await db.event_messages.delete_one({"_id": ObjectId(message_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Event message not found")
    return {"message": "Event message deleted"}

# App Settings
@api_router.get("/settings")
async def get_settings():
    settings = await db.app_settings.find_one()
    if not settings:
        # Return default settings if none exist
        return {
            "welcome_title": "Welcome to Sapphire 2025",
            "welcome_subtitle": "Quick access to key narratives, services, and client stories for effective customer conversations."
        }
    return serialize_doc(settings)

@api_router.put("/settings")
async def update_settings(settings: dict):
    settings.pop("_id", None)
    settings.pop("id", None)
    settings["updated_at"] = datetime.utcnow()
    
    # Check if settings exist
    existing = await db.app_settings.find_one()
    if existing:
        await db.app_settings.update_one(
            {"_id": existing["_id"]},
            {"$set": settings}
        )
    else:
        await db.app_settings.insert_one(settings)
    
    return {"message": "Settings updated successfully"}

# Search
@api_router.get("/search")
async def search(q: str = Query(..., min_length=1)):
    query = q.lower()
    results = {
        "narratives": [],
        "services": [],
        "products": [],
        "clients": [],
        "event_messages": []
    }
    
    # Search narratives
    narratives = await db.narratives.find({
        "$or": [
            {"title": {"$regex": query, "$options": "i"}},
            {"content": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(50)
    results["narratives"] = [serialize_doc(n) for n in narratives]
    
    # Search services
    services = await db.services.find({
        "$or": [
            {"name": {"$regex": query, "$options": "i"}},
            {"short_description": {"$regex": query, "$options": "i"}},
            {"full_description": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(50)
    results["services"] = [serialize_doc(s) for s in services]
    
    # Search products
    products = await db.products.find({
        "$or": [
            {"name": {"$regex": query, "$options": "i"}},
            {"description": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(50)
    results["products"] = [serialize_doc(p) for p in products]
    
    # Search clients
    clients = await db.clients.find({
        "$or": [
            {"name": {"$regex": query, "$options": "i"}},
            {"industry": {"$regex": query, "$options": "i"}},
            {"use_case_summary": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(50)
    results["clients"] = [serialize_doc(c) for c in clients]
    
    # Search event messages
    messages = await db.event_messages.find({
        "$or": [
            {"title": {"$regex": query, "$options": "i"}},
            {"content": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }).to_list(50)
    results["event_messages"] = [serialize_doc(m) for m in messages]
    
    return results

# Favorites
@api_router.get("/favorites", response_model=List[Favorite])
async def get_favorites():
    favorites = await db.favorites.find().to_list(1000)
    return [serialize_doc(f) for f in favorites]

@api_router.post("/favorites")
async def add_favorite(favorite: Favorite):
    # Check if already favorited
    existing = await db.favorites.find_one({
        "item_id": favorite.item_id,
        "item_type": favorite.item_type
    })
    if existing:
        return {"message": "Already favorited", "id": str(existing["_id"])}
    
    result = await db.favorites.insert_one(favorite.model_dump(exclude={"id"}))
    return {"message": "Added to favorites", "id": str(result.inserted_id)}

@api_router.delete("/favorites/{item_id}")
async def remove_favorite(item_id: str):
    result = await db.favorites.delete_one({"item_id": item_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Favorite not found")
    return {"message": "Removed from favorites"}

# Seed data endpoint
@api_router.post("/seed-data")
async def seed_data():
    # Clear existing data
    await db.narratives.delete_many({})
    await db.services.delete_many({})
    await db.products.delete_many({})
    await db.clients.delete_many({})
    await db.event_messages.delete_many({})
    await db.app_settings.delete_many({})
    
    # Seed app settings
    app_settings = {
        "welcome_title": "Welcome to Sapphire 2025",
        "welcome_subtitle": "Quick access to key narratives, services, and client stories for effective customer conversations.",
        "updated_at": datetime.utcnow()
    }
    await db.app_settings.insert_one(app_settings)
    
    # Seed narratives
    narratives = [
        {
            "title": "Acuiti Labs Elevator Pitch",
            "content": "Acuiti Labs is a specialized SAP consulting partner focused on Quote-to-Cash (Q2C) transformations. We help enterprises modernize their revenue operations through SAP BRIM, CPQ, and Subscription Billing solutions. Our accelerators reduce implementation time by 40% while ensuring best-practice adoption.",
            "category": "elevator_pitch",
            "tags": ["q2c", "sap", "consulting", "transformation"]
        },
        {
            "title": "Why Choose Acuiti Labs",
            "content": "Unlike general SAP consultancies, we exclusively focus on Quote-to-Cash processes. Our team has delivered 50+ Q2C transformations across telecommunications, utilities, and manufacturing. We combine deep SAP expertise with industry-specific accelerators that dramatically reduce time-to-value.",
            "category": "positioning",
            "tags": ["expertise", "q2c", "specialization", "value"]
        },
        {
            "title": "Value Proposition",
            "content": "We deliver measurable business outcomes: 40% faster implementations, 30% reduction in revenue leakage, and seamless migration from legacy billing systems. Our proven methodology ensures you're live on SAP BRIM with minimal business disruption while maximizing ROI.",
            "category": "value_prop",
            "tags": ["roi", "efficiency", "outcomes", "brim"]
        }
    ]
    await db.narratives.insert_many(narratives)
    
    # Seed services
    services = [
        {
            "name": "SAP BRIM Implementation",
            "short_description": "End-to-end implementation of SAP Billing and Revenue Innovation Management",
            "full_description": "Comprehensive SAP BRIM implementation services covering Convergent Charging, Convergent Invoicing, Contract Accounts Receivable and Payable, and Subscription Order Management. We handle everything from blueprint design to go-live support and hypercare.",
            "key_features": [
                "Blueprint design and requirements gathering",
                "System configuration and customization",
                "Data migration from legacy systems",
                "Integration with existing SAP landscape",
                "User training and change management",
                "Go-live support and hypercare"
            ],
            "tags": ["brim", "implementation", "billing", "revenue"]
        },
        {
            "name": "Quote-to-Cash (Q2C) Transformation",
            "short_description": "Complete Q2C process optimization and system integration",
            "full_description": "Transform your entire Quote-to-Cash lifecycle with integrated solutions spanning CPQ, order management, fulfillment, billing, and revenue recognition. We ensure seamless data flow and process automation across all touchpoints.",
            "key_features": [
                "End-to-end process analysis and optimization",
                "CPQ to billing integration",
                "Revenue recognition automation",
                "Customer self-service portals",
                "Real-time analytics and reporting",
                "Compliance and audit readiness"
            ],
            "tags": ["q2c", "transformation", "cpq", "automation"]
        },
        {
            "name": "SAP CPQ (Configure, Price, Quote)",
            "short_description": "Intelligent product configuration and pricing solutions",
            "full_description": "Streamline your sales process with SAP CPQ. Enable your sales teams to generate accurate quotes quickly with guided selling, dynamic pricing, and approval workflows. Reduce quote errors and accelerate deal closure.",
            "key_features": [
                "Guided selling and product configuration",
                "Dynamic pricing and discount management",
                "Approval workflows and deal desk",
                "Document generation and e-signature",
                "CRM integration (Salesforce, SAP C4C)",
                "Mobile-responsive quote creation"
            ],
            "tags": ["cpq", "quoting", "pricing", "sales"]
        },
        {
            "name": "Subscription Billing",
            "short_description": "Modern subscription and recurring revenue management",
            "full_description": "Launch and scale subscription-based business models with confidence. Our subscription billing solutions handle complex pricing models, usage-based billing, proration, renewals, and revenue recognition for subscription services.",
            "key_features": [
                "Flexible subscription models (tiered, usage-based, hybrid)",
                "Automated recurring billing and invoicing",
                "Proration and mid-cycle changes",
                "Renewal management and upsell workflows",
                "Revenue recognition (ASC 606 / IFRS 15)",
                "Customer self-service portal"
            ],
            "tags": ["subscription", "recurring", "billing", "revenue"]
        },
        {
            "name": "Convergent Charging",
            "short_description": "Real-time charging for telecommunications and utilities",
            "full_description": "Implement real-time charging capabilities for prepaid and postpaid services. Support complex rating rules, balance management, and multi-currency charging for telecommunications, utilities, and IoT monetization.",
            "key_features": [
                "Real-time balance checking and reservation",
                "Flexible rating and charging rules",
                "Multi-currency and taxation support",
                "Prepaid and postpaid convergence",
                "Partner settlement and wholesale charging",
                "IoT and usage-based monetization"
            ],
            "tags": ["charging", "rating", "telecom", "utilities"]
        }
    ]
    await db.services.insert_many(services)
    
    # Seed products/accelerators
    products = [
        {
            "name": "Rapid BRIM Accelerator",
            "description": "Pre-configured SAP BRIM templates and best-practice configurations that reduce implementation time by 40%. Includes industry-specific scenarios for telecommunications, utilities, and manufacturing.",
            "differentiators": [
                "Reduces implementation time from 12 months to 7 months",
                "Pre-built integration templates for common systems",
                "Industry-specific rate plans and product catalogs",
                "Automated testing frameworks included"
            ],
            "use_cases": [
                "Telecommunications service providers launching new offerings",
                "Utilities transitioning to smart metering and time-of-use billing",
                "Manufacturing companies adding subscription services"
            ],
            "tags": ["accelerator", "brim", "implementation", "templates"]
        },
        {
            "name": "Migration Toolkit",
            "description": "Automated data migration tools for transitioning from legacy billing systems to SAP BRIM. Handles customer data, product catalogs, rate plans, and historical transactions with validation and reconciliation.",
            "differentiators": [
                "Supports 15+ legacy billing systems out of the box",
                "Automated data cleansing and validation",
                "Zero revenue loss during migration",
                "Parallel run capabilities for risk mitigation"
            ],
            "use_cases": [
                "Replacing legacy Amdocs or Oracle BRM systems",
                "Consolidating multiple billing systems post-merger",
                "Migrating from on-premise to cloud billing"
            ],
            "tags": ["migration", "data", "legacy", "automation"]
        },
        {
            "name": "Analytics Dashboard",
            "description": "Real-time Q2C analytics and KPI monitoring dashboard built on SAP Analytics Cloud. Pre-configured metrics for revenue performance, quote conversion, billing accuracy, and customer lifetime value.",
            "differentiators": [
                "Real-time data visualization and alerts",
                "Pre-built KPIs aligned with Q2C best practices",
                "Mobile-responsive executive dashboards",
                "Integration with SAP BRIM and third-party systems"
            ],
            "use_cases": [
                "Executive visibility into revenue operations",
                "Sales performance tracking and forecasting",
                "Billing accuracy monitoring and reconciliation",
                "Customer churn prediction and retention analytics"
            ],
            "tags": ["analytics", "dashboard", "kpi", "reporting"]
        },
        {
            "name": "Self-Service Portal",
            "description": "Customer-facing portal for subscription management, usage monitoring, and self-service billing. Built with SAP Fiori and fully integrated with SAP BRIM backend systems.",
            "differentiators": [
                "Modern, mobile-first user experience",
                "Real-time usage and balance visibility",
                "Self-service plan changes and upgrades",
                "Integrated payment processing and history"
            ],
            "use_cases": [
                "Reducing customer service call volume",
                "Enabling customer-driven upsells and cross-sells",
                "Providing transparency into usage and billing",
                "Automating payment collection and renewals"
            ],
            "tags": ["portal", "self-service", "customer", "fiori"]
        }
    ]
    await db.products.insert_many(products)
    
    # Seed clients
    clients = [
        {
            "name": "Global Telecom Solutions",
            "industry": "Telecommunications",
            "use_case_summary": "Implemented end-to-end SAP BRIM solution for 5G service launch. Enabled real-time charging for IoT devices and network slicing. Reduced time-to-market for new offerings from 6 months to 3 weeks.",
            "services_provided": ["SAP BRIM Implementation", "Convergent Charging", "Migration Toolkit"],
            "tags": ["telecom", "5g", "iot", "real-time"]
        },
        {
            "name": "Northeast Energy Partners",
            "industry": "Utilities",
            "use_case_summary": "Transformed billing operations to support smart meters and time-of-use pricing. Integrated with AMI systems for automated meter reading. Achieved 99.8% billing accuracy and 40% reduction in customer disputes.",
            "services_provided": ["SAP BRIM Implementation", "Q2C Transformation", "Analytics Dashboard"],
            "tags": ["utilities", "smart-meter", "time-of-use", "ami"]
        },
        {
            "name": "Industrial Equipment Corp",
            "industry": "Manufacturing",
            "use_case_summary": "Launched equipment-as-a-service subscription model. Integrated IoT sensors with usage-based billing. Grew recurring revenue from 0% to 35% of total revenue in 18 months.",
            "services_provided": ["Subscription Billing", "CPQ", "Self-Service Portal"],
            "tags": ["manufacturing", "eaas", "subscription", "iot"]
        },
        {
            "name": "MediaStream Global",
            "industry": "Media & Entertainment",
            "use_case_summary": "Implemented multi-tier subscription platform for streaming services. Supports promotional pricing, bundling, and partner revenue sharing. Processes 10M+ transactions monthly with 99.99% uptime.",
            "services_provided": ["Subscription Billing", "CPQ", "Analytics Dashboard"],
            "tags": ["media", "streaming", "subscription", "scale"]
        },
        {
            "name": "HealthTech Innovations",
            "industry": "Healthcare Technology",
            "use_case_summary": "Built SaaS billing platform for healthcare software suite. Supports per-patient pricing, usage tiers, and compliance reporting. Achieved SOC 2 certification and HIPAA compliance.",
            "services_provided": ["Subscription Billing", "Q2C Transformation", "Self-Service Portal"],
            "tags": ["healthcare", "saas", "compliance", "per-user"]
        },
        {
            "name": "CloudConnect Systems",
            "industry": "Technology",
            "use_case_summary": "Migrated from legacy billing to SAP BRIM for cloud services. Consolidated 3 billing systems post-acquisition. Reduced billing errors by 85% and accelerated month-end close by 60%.",
            "services_provided": ["Migration Toolkit", "SAP BRIM Implementation", "Analytics Dashboard"],
            "tags": ["technology", "cloud", "migration", "consolidation"]
        }
    ]
    await db.clients.insert_many(clients)
    
    # Seed event messages
    event_messages = [
        {
            "title": "Sapphire 2025: Key Themes",
            "content": "Focus conversations on AI-powered revenue optimization, subscription economy transformation, and cloud-first architecture. Highlight our new AI-assisted product configuration capabilities in CPQ.",
            "priority": "high",
            "tags": ["sapphire", "ai", "themes", "strategy"]
        },
        {
            "title": "New Accelerator Launch",
            "content": "Announcing Rapid BRIM 2.0 at Sapphire - now with 50% faster deployment and built-in AI recommendations for rate plan optimization. Use this as a conversation starter with prospects.",
            "priority": "high",
            "tags": ["launch", "accelerator", "announcement", "sapphire"]
        },
        {
            "title": "Competitive Positioning",
            "content": "When competing against Deloitte or Accenture, emphasize our Q2C specialization vs. their generalist approach. Reference our 98% customer satisfaction score and 40% faster implementations.",
            "priority": "high",
            "tags": ["competitive", "positioning", "differentiators"]
        },
        {
            "title": "Partner Ecosystem Update",
            "content": "New partnerships with AWS and Zuora strengthen our cloud billing capabilities. Mention our certified integration with Salesforce Revenue Cloud for end-to-end Q2C.",
            "priority": "medium",
            "tags": ["partners", "ecosystem", "integrations"]
        },
        {
            "title": "Industry Focus Areas",
            "content": "Priority industries for Sapphire: Telecommunications (5G monetization), Utilities (smart grid billing), Manufacturing (servitization). Tailor conversations to prospect's industry challenges.",
            "priority": "medium",
            "tags": ["industries", "verticals", "focus"]
        },
        {
            "title": "Success Metrics to Share",
            "content": "Key stats: 50+ Q2C transformations delivered, $2B+ in annual revenue managed, 40% average implementation time reduction, 98% customer satisfaction. Use these to build credibility.",
            "priority": "medium",
            "tags": ["metrics", "success", "credibility", "stats"]
        },
        {
            "title": "Meeting Schedule",
            "content": "Remember to log all prospect conversations in CRM. Schedule follow-ups before leaving each meeting. Coordinate with solutions team for technical deep-dives post-Sapphire.",
            "priority": "low",
            "tags": ["logistics", "process", "follow-up"]
        }
    ]
    await db.event_messages.insert_many(event_messages)
    
    return {"message": "Data seeded successfully"}

# Admin Panel endpoint - add before including router
@api_router.get("/admin", response_class=HTMLResponse)
async def admin_panel():
    admin_html_path = Path(__file__).parent / "static" / "admin.html"
    with open(admin_html_path, 'r') as f:
        return f.read()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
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
