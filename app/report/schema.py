from dataclasses import dataclass
from plotly.graph_objects import Figure
@dataclass
class ReportResponse:
    first: Figure
    second: Figure
    third: Figure