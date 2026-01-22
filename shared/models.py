from pydantic import BaseModel, constr, validator
from typing import Optional
from datetime import datetime

KeywordType = constr(strip_whitespace=True, min_length=1, max_length=100)
DescriptionType = constr(strip_whitespace=True, min_length=1, max_length=2000)
RelationType = constr(strip_whitespace=True, min_length=1, max_length=60)

class TermCreate(BaseModel):
    keyword: KeywordType
    description: DescriptionType

    @validator('keyword')
    def lower_keyword(cls, v):
        return v.lower()

class TermUpdate(BaseModel):
    keyword: KeywordType
    description: DescriptionType

    @validator('keyword')
    def lower_keyword(cls, v):
        return v.lower()

class TermDB(BaseModel):
    keyword: KeywordType
    description: DescriptionType
    created_at: Optional[datetime]
    updated_at: Optional[datetime]