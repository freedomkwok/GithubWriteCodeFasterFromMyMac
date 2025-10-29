from pydantic import BaseModel, Field

class CreateQuery(BaseModel):
    """Query to create a new environment."""
    env_idx: int = Field(..., description="Environment index to create or reset")
    dataset: Optional[int] = Field(None, description="Dataset ID to use, -1 means no dataset")

class CreateResponse(BaseModel):
    """Response after creating an environment."""
    env_idx: int = Field(..., description="The environment index that was created")
    is_owner: bool = Field(..., description="Whether the current user owns this environment")
    owner_email: str = Field(..., description="Email address of the environment owner")
    owner_name: str = Field(..., description="Display name of the environment owner")

# Example functions with the decorator
@MCP_Tool_Definition
def create_environment(create_query: CreateQuery) -> CreateResponse:
    """
    Create a new Gmail calendar environment.
    
    This function initializes a new environment with the specified dataset
    and returns ownership information.
    """
    pass

@MCP_Tool_Definition
def list_calendars() -> List[str]:
    """
    List all available calendars in the user's Gmail account.
    """
    pass

@MCP_Tool_Definition
def create_event(calendar_id: str, summary: str, start_time: str, end_time: str, 
                description: Optional[str] = None) -> dict:
    """
    Create a new event in a calendar.
    """
    pass