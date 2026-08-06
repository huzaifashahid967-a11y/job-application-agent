from pydantic import BaseModel


class AuthRequest(BaseModel):
    email: str
    password: str


class GenerateApplicationRequest(BaseModel):
    job_url: str


class UpdateStatusRequest(BaseModel):
    status: str
