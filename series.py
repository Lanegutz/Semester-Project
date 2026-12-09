# The BLS series used in this project (all monthly)

series = {
    "CES0000000001": "Total nonfarm employment",
    "LNS14000000": "Unemployment rate",
    # Labor market data
    "LNS13327709": "U-6 underutilization rate",
    "LNS11300000": "Labor force participation rate",
    "LNS12300000": "Employment-population ratio",
    "LNS11300060": "Participation rate, ages 25-54",
    "LNS12300060": "Employment-population ratio, ages 25-54",
    "LNS12032194": "Part time for economic reasons",
    "LNS13008636": "Unemployed 27 weeks or longer",
    # Unemployment rates
    "LNS14000025": "Unemployment rate: men 20+",
    "LNS14000026": "Unemployment rate: women 20+",
    "LNS14000012": "Unemployment rate: ages 16-19",
    "LNS14000003": "Unemployment rate: White",
    "LNS14000006": "Unemployment rate: Black or African American",
    "LNS14032183": "Unemployment rate: Asian",
    "LNS14000009": "Unemployment rate: Hispanic or Latino",
    # International trade prices
    "EIUIR": "Import price index (all imports)",
    "EIUIQ": "Export price index (all exports)",
}

# Series that can be compared on the "Unemployment by group" tab
group_series = [
    "LNS14000025",
    "LNS14000026",
    "LNS14000012",
    "LNS14000003",
    "LNS14000006",
    "LNS14032183",
    "LNS14000009",
]
