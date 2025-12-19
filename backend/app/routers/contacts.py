from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from typing import List, Optional
from datetime import datetime

from app.models.contact import Contact, ContactCreate, ContactUpdate
from app.models.user import User
from app.models.membership import MembershipRole, OrganizationContext
from app.core.database import get_database
from app.core.responses import create_success_response
from app.core.dependencies import (
    get_current_active_user, get_organization_context, 
    require_org_editor, require_org_viewer, get_common_services, CommonServices
)


router = APIRouter(
    prefix="/contacts",
    tags=["contacts"],
    responses={404: {"description": "Not found"}},
)


@router.post("/")
async def create_contact(
    request: Request,
    contact: ContactCreate,
    background_tasks: BackgroundTasks,
    org_context: OrganizationContext = Depends(require_org_editor),
    db=Depends(get_database),
    services: CommonServices = Depends(get_common_services)
):
    """Create a new contact."""
    organization_id = org_context.organization_id
    user_role = org_context.user_role
    
    contact_dict = contact.dict()
    contact_dict["organization_id"] = organization_id
    contact_obj = Contact(**contact_dict)
    await db.contacts.insert_one(contact_obj.dict())
    
    # Schedule cache invalidation as background task
    background_tasks.add_task(services.cache.invalidate_dashboard_stats, organization_id)
    
    return create_success_response(
        data=contact_obj.dict(),
        message="Contact created successfully",
        request=request
    )


@router.get("/")
async def get_contacts(
    request: Request,
    search: Optional[str] = None,
    org_context: OrganizationContext = Depends(require_org_viewer),
    db=Depends(get_database)
):
    """Get all contacts with optional search."""
    organization_id = org_context.organization_id
    
    query = {"organization_id": organization_id}
    if search:
        query["$and"] = [
            {"organization_id": organization_id},
            {
                "$or": [
                    {"first_name": {"$regex": search, "$options": "i"}},
                    {"last_name": {"$regex": search, "$options": "i"}},
                    {"email": {"$regex": search, "$options": "i"}},
                    {"company": {"$regex": search, "$options": "i"}}
                ]
            }
        ]
    
    contacts = await db.contacts.find(query).sort("created_at", -1).to_list(1000)
    contacts_list = [Contact(**contact).dict() for contact in contacts]
    
    return create_success_response(
        data=contacts_list,
        message=f"Retrieved {len(contacts_list)} contacts",
        request=request
    )


@router.get("/{contact_id}")
async def get_contact(
    request: Request,
    contact_id: str,
    org_context: OrganizationContext = Depends(require_org_viewer),
    db=Depends(get_database)
):
    """Get a specific contact by ID."""
    organization_id = org_context.organization_id
    
    contact = await db.contacts.find_one({
        "id": contact_id,
        "organization_id": organization_id
    })
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return create_success_response(
        data=Contact(**contact).dict(),
        message="Contact retrieved successfully",
        request=request
    )


@router.put("/{contact_id}")
async def update_contact(
    request: Request,
    contact_id: str,
    contact: ContactUpdate,
    background_tasks: BackgroundTasks,
    org_context: OrganizationContext = Depends(require_org_editor),
    db=Depends(get_database)
):
    """Update a contact."""
    organization_id = org_context.organization_id
    
    update_data = {k: v for k, v in contact.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    result = await db.contacts.update_one(
        {"id": contact_id, "organization_id": organization_id}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    # Contact updates don't affect dashboard stats (only counts matter, not individual contact details)
    # No cache invalidation needed for updates
    
    updated_contact = await db.contacts.find_one({
        "id": contact_id,
        "organization_id": organization_id
    })
    
    return create_success_response(
        data=Contact(**updated_contact).dict(),
        message="Contact updated successfully",
        request=request
    )


@router.delete("/{contact_id}")
async def delete_contact(
    request: Request,
    contact_id: str,
    background_tasks: BackgroundTasks,
    org_context: OrganizationContext = Depends(require_org_editor),
    db=Depends(get_database),
    services: CommonServices = Depends(get_common_services)
):
    """Delete a contact."""
    organization_id = org_context.organization_id
    
    result = await db.contacts.delete_one({
        "id": contact_id,
        "organization_id": organization_id
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    # Schedule cache invalidation as background task
    background_tasks.add_task(services.cache.invalidate_dashboard_stats, organization_id)
    
    return create_success_response(
        data={"id": contact_id},
        message="Contact deleted successfully",
        request=request
    )
