from typing import Generic, TypeVar
from pydantic import BaseModel, Field
T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    """
    Base schema for API responses.
    This is used to define the structure of the response returned by the API.
    """

    isError: bool = Field(
        default=False, description="Whether the request fails"
    )
    message: str = Field(
        "",
        description="A message providing additional information about the response.",
    )
    data: T = Field(
        default_factory=dict, description="The data returned by the API."
    )