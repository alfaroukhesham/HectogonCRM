from typing import List, Optional, TYPE_CHECKING, Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
import logging
from bson import ObjectId

if TYPE_CHECKING:
    from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_database
from app.core.responses import create_success_response
from app.core.dependencies import (
    get_current_active_user, get_organization_context, require_org_admin,
    get_organization_service, get_membership_service
)
from app.models.user import User
from app.models.organization import (
    Organization, OrganizationCreate, OrganizationUpdate, OrganizationResponse
)
from app.models.membership import (
    MembershipRole, MembershipCreate, MembershipStatus,
    OrganizationMembershipResponse, OrganizationContext
)
from app.services import OrganizationService, MembershipService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("/")
async def create_organization(
    request: Request,
    organization_data: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Any = Depends(get_database),
    org_service: OrganizationService = Depends(get_organization_service),
    membership_service: MembershipService = Depends(get_membership_service)
):
    """Create a new organization."""
    try:
        # Start a client session
        async with await db.client.start_session() as session:
            # Start a transaction
            async with session.start_transaction():
                try:
                    # Create organization
                    organization = await org_service.create_organization(
                        organization_data, current_user.id, session=session
                    )
                    
                    # Create admin membership for creator
                    membership_data = MembershipCreate(
                        user_id=current_user.id,
                        organization_id=organization.id,
                        role=MembershipRole.ADMIN,
                        status=MembershipStatus.ACTIVE
                    )
                    await membership_service.create_membership(membership_data, session=session)
                    
                except Exception as e:
                    # The transaction will be automatically aborted on an exception
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Failed to create organization."
                    ) from e
        
        return create_success_response(
            data=OrganizationResponse(**organization.dict()).dict(),
            message="Organization created successfully",
            request=request
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise


@router.get("/")
async def get_user_organizations(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    membership_service: MembershipService = Depends(get_membership_service)
):
    """Get all organizations the current user belongs to."""
    try:
        logger.info(f"Loading organizations for user: {current_user.id}")
        
        memberships = await membership_service.get_user_memberships(
            current_user.id, 
            MembershipStatus.ACTIVE
        )
        
        logger.info(f"Found {len(memberships)} organizations for user {current_user.id}")
        
        if not memberships:
            logger.warning(f"No organizations found for user {current_user.id}")
        
        # Convert to list of dicts for serialization
        memberships_data = [m.dict() for m in memberships]
        
        return create_success_response(
            data=memberships_data,
            message=f"Retrieved {len(memberships)} organizations",
            request=request
        )
        
    except Exception as e:
        logger.error(f"Error loading organizations for user {current_user.id}: {str(e)}")
        logger.error(f"Exception type: {type(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load organizations: {str(e)}"
        )


@router.get("/debug/{user_id}")
async def debug_user_organizations(
    request: Request,
    user_id: str,
    db: Any = Depends(get_database)
):
    """Debug endpoint to check user organizations directly from database."""
    try:
        # Check if user exists
        user_count = await db.users.count_documents({"_id": ObjectId(user_id)})
        logger.info(f"User {user_id} exists: {user_count > 0}")
        
        # Check memberships
        memberships = await db.memberships.find({"user_id": user_id}).to_list(100)
        logger.info(f"Found {len(memberships)} raw memberships for user {user_id}")
        
        # Check organizations
        org_ids = [m["organization_id"] for m in memberships]
        organizations = []
        for org_id in org_ids:
            try:
                org = await db.organizations.find_one({"_id": ObjectId(org_id)})
                if org:
                    org["_id"] = str(org["_id"])
                    organizations.append(org)
            except Exception as e:
                logger.error(f"Error loading organization {org_id}: {str(e)}")
        
        logger.info(f"Found {len(organizations)} organizations for user {user_id}")
        
        return create_success_response(
            data={
                "user_exists": user_count > 0,
                "memberships_count": len(memberships),
                "organizations_count": len(organizations),
                "memberships": memberships,
                "organizations": organizations
            },
            message="Debug information retrieved",
            request=request
        )
        
    except Exception as e:
        logger.error(f"Debug error: {str(e)}")
        return create_success_response(
            data={"error": str(e)},
            message="Debug error occurred",
            request=request
        )


@router.get("/{organization_id}")
async def get_organization(
    request: Request,
    organization_id: str,
    current_user: User = Depends(get_current_active_user),
    org_service: OrganizationService = Depends(get_organization_service),
    membership_service: MembershipService = Depends(get_membership_service)
):
    """Get organization details."""
    # Check if user has access to this organization
    user_role = await membership_service.check_user_role(current_user.id, organization_id)
    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )
    
    organization = await org_service.get_organization(organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return create_success_response(
        data=OrganizationResponse(**organization.dict()).dict(),
        message="Organization retrieved successfully",
        request=request
    )


@router.put("/{organization_id}")
async def update_organization(
    request: Request,
    organization_id: str,
    organization_data: OrganizationUpdate,
    org_context: OrganizationContext = Depends(require_org_admin),
    org_service: OrganizationService = Depends(get_organization_service)
):
    """Update organization (admin only)."""
    organization = await org_service.update_organization(organization_id, organization_data)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return create_success_response(
        data=OrganizationResponse(**organization.dict()).dict(),
        message="Organization updated successfully",
        request=request
    )


@router.delete("/{organization_id}")
async def delete_organization(
    request: Request,
    organization_id: str,
    org_context: OrganizationContext = Depends(require_org_admin),
    org_service: OrganizationService = Depends(get_organization_service)
):
    """Delete organization (admin only)."""
    success = await org_service.delete_organization(organization_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return create_success_response(
        data={"id": organization_id},
        message="Organization deleted successfully",
        request=request
    )
