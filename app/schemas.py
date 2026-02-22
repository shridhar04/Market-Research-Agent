from pydantic import BaseModel , Field

class ResearchRequest(BaseModel):
    objective:str = Field(..., min_length=10, max_length=500, description="The research objective or question to be answered.")
    market:str = Field(default = "Quick Commerce", description="The market or industry to focus the research on.")
    region:str = Field(default = "India", description = "The geographic region to focus the research on.")
    competitors:list[str] = Field(default_factory=list, description="A list of key competitors to analyze in the research.")
    data_sources:list[str] = Field(default_factory=list, description="A list of data sources to use for the research, such as news articles, reports, or databases.")
    include_mock_data:bool = True

class ResearchResponse(BaseModel):
    report_id: str = Field(..., description="A unique identifier for the generated research report.")
    summary:dict = Field(..., description="A summary of the research findings, including key insights and conclusions.")
    report_markdown:str = Field(..., description="The full research report in markdown format, including sections such as introduction, methodology, findings, and recommendations.")
    artifacts:dict = Field(..., description="A dictionary of any additional artifacts generated during the research process, such as charts, tables, or raw data files.")
    