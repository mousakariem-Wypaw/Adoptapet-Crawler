import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import os
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
LOCATIONS_FILE = os.path.join(DATA_DIR, "US_States_Cities_PostalCodes.xlsx")
ORGANIZATIONS_FILE = os.path.join(DATA_DIR, "NonProfit_Organizations.xlsx")

# Column definitions
ORG_COLUMNS = [
    "ID", "Name", "Email", "Phone", "Website", "Contact Person",
    "Address", "City", "State", "Postal Code", "Country",
    "Pet Types", "Organization Type", "Description",
    "Facebook", "Instagram", "Twitter",
    "Source URL", "Crawled At", "Status", "Notes"
]

LOC_COLUMNS = [
    "State Code", "State Name", "City", "Postal Code",
    "County", "Latitude", "Longitude", "Timezone"
]


class SheetService:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)

    def _style_header(self, ws, row: int, num_cols: int, fill_color: str = "1a56db"):
        fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
        font = Font(bold=True, color="FFFFFF", size=11)
        alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        border = Border(
            bottom=Side(style="medium", color="FFFFFF"),
            right=Side(style="thin", color="FFFFFF"),
        )
        for col in range(1, num_cols + 1):
            cell = ws.cell(row=row, column=col)
            cell.fill = fill
            cell.font = font
            cell.alignment = alignment
            cell.border = border

    def initialize_sheets(self):
        self._init_organizations_sheet()
        self._init_locations_sheet()

    def _init_organizations_sheet(self):
        if os.path.exists(ORGANIZATIONS_FILE):
            logger.info("Organizations sheet already exists")
            return

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Organizations"

        for col_idx, col_name in enumerate(ORG_COLUMNS, 1):
            ws.cell(row=1, column=col_idx, value=col_name)

        self._style_header(ws, 1, len(ORG_COLUMNS), "1a56db")

        # Set column widths
        col_widths = {
            "ID": 8, "Name": 35, "Email": 30, "Phone": 18, "Website": 30,
            "Contact Person": 22, "Address": 35, "City": 20, "State": 15,
            "Postal Code": 12, "Country": 12, "Pet Types": 20,
            "Organization Type": 20, "Description": 40, "Facebook": 25,
            "Instagram": 25, "Twitter": 25, "Source URL": 35,
            "Crawled At": 20, "Status": 12, "Notes": 30
        }
        for col_idx, col_name in enumerate(ORG_COLUMNS, 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = col_widths.get(col_name, 15)

        ws.row_dimensions[1].height = 35
        ws.freeze_panes = "A2"
        wb.save(ORGANIZATIONS_FILE)
        logger.info("✅ Organizations sheet created")

    def _init_locations_sheet(self):
        if os.path.exists(LOCATIONS_FILE):
            logger.info("Locations sheet already exists")
            return

        logger.info("Creating US Locations sheet with postal codes...")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "US_Locations"

        for col_idx, col_name in enumerate(LOC_COLUMNS, 1):
            ws.cell(row=1, column=col_idx, value=col_name)

        self._style_header(ws, 1, len(LOC_COLUMNS), "0e7c59")

        # Comprehensive US States with major cities and postal codes
        us_data = self._get_us_location_data()
        for row_idx, row_data in enumerate(us_data, 2):
            for col_idx, value in enumerate(row_data, 1):
                ws.cell(row=row_idx, column=col_idx, value=value)
            # Alternate row color
            if row_idx % 2 == 0:
                fill = PatternFill(start_color="f0fdf4", end_color="f0fdf4", fill_type="solid")
                for col_idx in range(1, len(LOC_COLUMNS) + 1):
                    ws.cell(row=row_idx, column=col_idx).fill = fill

        col_widths_loc = {
            "State Code": 12, "State Name": 20, "City": 25,
            "Postal Code": 12, "County": 22, "Latitude": 12,
            "Longitude": 12, "Timezone": 18
        }
        for col_idx, col_name in enumerate(LOC_COLUMNS, 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = col_widths_loc.get(col_name, 15)

        ws.freeze_panes = "A2"
        wb.save(LOCATIONS_FILE)
        logger.info(f"✅ Locations sheet created with {len(us_data)} entries")

    def _get_us_location_data(self) -> List[List]:
        """Returns comprehensive US state/city/postal code data"""
        data = [
            # [State Code, State Name, City, Postal Code, County, Lat, Lon, Timezone]
            ["AL", "Alabama", "Birmingham", "35201", "Jefferson", 33.5207, -86.8025, "America/Chicago"],
            ["AL", "Alabama", "Montgomery", "36101", "Montgomery", 32.3792, -86.3077, "America/Chicago"],
            ["AL", "Alabama", "Huntsville", "35801", "Madison", 34.7304, -86.5861, "America/Chicago"],
            ["AL", "Alabama", "Mobile", "36601", "Mobile", 30.6954, -88.0399, "America/Chicago"],
            ["AK", "Alaska", "Anchorage", "99501", "Anchorage", 61.2181, -149.9003, "America/Anchorage"],
            ["AK", "Alaska", "Fairbanks", "99701", "Fairbanks North Star", 64.8378, -147.7164, "America/Anchorage"],
            ["AK", "Alaska", "Juneau", "99801", "Juneau", 58.3005, -134.4197, "America/Juneau"],
            ["AZ", "Arizona", "Phoenix", "85001", "Maricopa", 33.4484, -112.0740, "America/Phoenix"],
            ["AZ", "Arizona", "Tucson", "85701", "Pima", 32.2226, -110.9747, "America/Phoenix"],
            ["AZ", "Arizona", "Mesa", "85201", "Maricopa", 33.4152, -111.8315, "America/Phoenix"],
            ["AZ", "Arizona", "Scottsdale", "85250", "Maricopa", 33.4942, -111.9261, "America/Phoenix"],
            ["AZ", "Arizona", "Flagstaff", "86001", "Coconino", 35.1983, -111.6513, "America/Phoenix"],
            ["AR", "Arkansas", "Little Rock", "72201", "Pulaski", 34.7465, -92.2896, "America/Chicago"],
            ["AR", "Arkansas", "Fort Smith", "72901", "Sebastian", 35.3859, -94.3985, "America/Chicago"],
            ["AR", "Arkansas", "Fayetteville", "72701", "Washington", 36.0626, -94.1574, "America/Chicago"],
            ["CA", "California", "Los Angeles", "90001", "Los Angeles", 34.0522, -118.2437, "America/Los_Angeles"],
            ["CA", "California", "San Francisco", "94102", "San Francisco", 37.7749, -122.4194, "America/Los_Angeles"],
            ["CA", "California", "San Diego", "92101", "San Diego", 32.7157, -117.1611, "America/Los_Angeles"],
            ["CA", "California", "San Jose", "95101", "Santa Clara", 37.3382, -121.8863, "America/Los_Angeles"],
            ["CA", "California", "Sacramento", "94203", "Sacramento", 38.5816, -121.4944, "America/Los_Angeles"],
            ["CA", "California", "Oakland", "94601", "Alameda", 37.8044, -122.2712, "America/Los_Angeles"],
            ["CA", "California", "Fresno", "93701", "Fresno", 36.7378, -119.7871, "America/Los_Angeles"],
            ["CA", "California", "Long Beach", "90801", "Los Angeles", 33.7701, -118.1937, "America/Los_Angeles"],
            ["CA", "California", "Bakersfield", "93301", "Kern", 35.3733, -119.0187, "America/Los_Angeles"],
            ["CA", "California", "Anaheim", "92801", "Orange", 33.8366, -117.9143, "America/Los_Angeles"],
            ["CA", "California", "Santa Ana", "92701", "Orange", 33.7455, -117.8677, "America/Los_Angeles"],
            ["CA", "California", "Riverside", "92501", "Riverside", 33.9533, -117.3962, "America/Los_Angeles"],
            ["CA", "California", "Stockton", "95201", "San Joaquin", 37.9577, -121.2908, "America/Los_Angeles"],
            ["CO", "Colorado", "Denver", "80201", "Denver", 39.7392, -104.9903, "America/Denver"],
            ["CO", "Colorado", "Colorado Springs", "80901", "El Paso", 38.8339, -104.8214, "America/Denver"],
            ["CO", "Colorado", "Aurora", "80010", "Arapahoe", 39.7294, -104.8319, "America/Denver"],
            ["CO", "Colorado", "Fort Collins", "80521", "Larimer", 40.5853, -105.0844, "America/Denver"],
            ["CO", "Colorado", "Boulder", "80301", "Boulder", 40.0150, -105.2705, "America/Denver"],
            ["CT", "Connecticut", "Hartford", "06101", "Hartford", 41.7658, -72.6851, "America/New_York"],
            ["CT", "Connecticut", "New Haven", "06501", "New Haven", 41.3083, -72.9279, "America/New_York"],
            ["CT", "Connecticut", "Bridgeport", "06601", "Fairfield", 41.1865, -73.1952, "America/New_York"],
            ["CT", "Connecticut", "Stamford", "06901", "Fairfield", 41.0534, -73.5387, "America/New_York"],
            ["DE", "Delaware", "Wilmington", "19801", "New Castle", 39.7447, -75.5484, "America/New_York"],
            ["DE", "Delaware", "Dover", "19901", "Kent", 39.1582, -75.5244, "America/New_York"],
            ["FL", "Florida", "Jacksonville", "32099", "Duval", 30.3322, -81.6557, "America/New_York"],
            ["FL", "Florida", "Miami", "33101", "Miami-Dade", 25.7617, -80.1918, "America/New_York"],
            ["FL", "Florida", "Tampa", "33601", "Hillsborough", 27.9506, -82.4572, "America/New_York"],
            ["FL", "Florida", "Orlando", "32801", "Orange", 28.5383, -81.3792, "America/New_York"],
            ["FL", "Florida", "St. Petersburg", "33701", "Pinellas", 27.7676, -82.6403, "America/New_York"],
            ["FL", "Florida", "Hialeah", "33010", "Miami-Dade", 25.8576, -80.2781, "America/New_York"],
            ["FL", "Florida", "Tallahassee", "32301", "Leon", 30.4518, -84.2807, "America/New_York"],
            ["FL", "Florida", "Fort Lauderdale", "33301", "Broward", 26.1224, -80.1373, "America/New_York"],
            ["GA", "Georgia", "Atlanta", "30301", "Fulton", 33.7490, -84.3880, "America/New_York"],
            ["GA", "Georgia", "Augusta", "30901", "Richmond", 33.4735, -82.0105, "America/New_York"],
            ["GA", "Georgia", "Columbus", "31901", "Muscogee", 32.4610, -84.9877, "America/New_York"],
            ["GA", "Georgia", "Savannah", "31401", "Chatham", 32.0835, -81.0998, "America/New_York"],
            ["HI", "Hawaii", "Honolulu", "96801", "Honolulu", 21.3069, -157.8583, "Pacific/Honolulu"],
            ["HI", "Hawaii", "Pearl City", "96782", "Honolulu", 21.3972, -157.9753, "Pacific/Honolulu"],
            ["HI", "Hawaii", "Hilo", "96720", "Hawaii", 19.7074, -155.0885, "Pacific/Honolulu"],
            ["ID", "Idaho", "Boise", "83701", "Ada", 43.6150, -116.2023, "America/Boise"],
            ["ID", "Idaho", "Nampa", "83651", "Canyon", 43.5407, -116.5635, "America/Boise"],
            ["ID", "Idaho", "Idaho Falls", "83401", "Bonneville", 43.4917, -112.0330, "America/Boise"],
            ["IL", "Illinois", "Chicago", "60601", "Cook", 41.8781, -87.6298, "America/Chicago"],
            ["IL", "Illinois", "Aurora", "60505", "Kane", 41.7606, -88.3201, "America/Chicago"],
            ["IL", "Illinois", "Naperville", "60540", "DuPage", 41.7508, -88.1535, "America/Chicago"],
            ["IL", "Illinois", "Rockford", "61101", "Winnebago", 42.2711, -89.0940, "America/Chicago"],
            ["IL", "Illinois", "Springfield", "62701", "Sangamon", 39.7817, -89.6501, "America/Chicago"],
            ["IN", "Indiana", "Indianapolis", "46201", "Marion", 39.7684, -86.1581, "America/Indiana/Indianapolis"],
            ["IN", "Indiana", "Fort Wayne", "46801", "Allen", 41.0793, -85.1394, "America/Indiana/Indianapolis"],
            ["IN", "Indiana", "Evansville", "47701", "Vanderburgh", 37.9716, -87.5711, "America/Chicago"],
            ["IA", "Iowa", "Des Moines", "50301", "Polk", 41.5868, -93.6250, "America/Chicago"],
            ["IA", "Iowa", "Cedar Rapids", "52401", "Linn", 41.9779, -91.6656, "America/Chicago"],
            ["KS", "Kansas", "Wichita", "67201", "Sedgwick", 37.6872, -97.3301, "America/Chicago"],
            ["KS", "Kansas", "Overland Park", "66201", "Johnson", 38.9822, -94.6708, "America/Chicago"],
            ["KS", "Kansas", "Kansas City", "66101", "Wyandotte", 39.1155, -94.6268, "America/Chicago"],
            ["KY", "Kentucky", "Louisville", "40201", "Jefferson", 38.2527, -85.7585, "America/Kentucky/Louisville"],
            ["KY", "Kentucky", "Lexington", "40501", "Fayette", 38.0406, -84.5037, "America/Kentucky/Louisville"],
            ["LA", "Louisiana", "New Orleans", "70112", "Orleans", 29.9511, -90.0715, "America/Chicago"],
            ["LA", "Louisiana", "Baton Rouge", "70801", "East Baton Rouge", 30.4515, -91.1871, "America/Chicago"],
            ["LA", "Louisiana", "Shreveport", "71101", "Caddo", 32.5252, -93.7502, "America/Chicago"],
            ["ME", "Maine", "Portland", "04101", "Cumberland", 43.6591, -70.2568, "America/New_York"],
            ["ME", "Maine", "Augusta", "04330", "Kennebec", 44.3106, -69.7795, "America/New_York"],
            ["MD", "Maryland", "Baltimore", "21201", "Baltimore City", 39.2904, -76.6122, "America/New_York"],
            ["MD", "Maryland", "Frederick", "21701", "Frederick", 39.4143, -77.4105, "America/New_York"],
            ["MD", "Maryland", "Rockville", "20850", "Montgomery", 39.0840, -77.1528, "America/New_York"],
            ["MA", "Massachusetts", "Boston", "02101", "Suffolk", 42.3601, -71.0589, "America/New_York"],
            ["MA", "Massachusetts", "Worcester", "01601", "Worcester", 42.2626, -71.8023, "America/New_York"],
            ["MA", "Massachusetts", "Springfield", "01101", "Hampden", 42.1015, -72.5898, "America/New_York"],
            ["MA", "Massachusetts", "Cambridge", "02138", "Middlesex", 42.3736, -71.1097, "America/New_York"],
            ["MI", "Michigan", "Detroit", "48201", "Wayne", 42.3314, -83.0458, "America/Detroit"],
            ["MI", "Michigan", "Grand Rapids", "49501", "Kent", 42.9634, -85.6681, "America/Detroit"],
            ["MI", "Michigan", "Warren", "48088", "Macomb", 42.4775, -83.0277, "America/Detroit"],
            ["MI", "Michigan", "Ann Arbor", "48103", "Washtenaw", 42.2808, -83.7430, "America/Detroit"],
            ["MN", "Minnesota", "Minneapolis", "55401", "Hennepin", 44.9778, -93.2650, "America/Chicago"],
            ["MN", "Minnesota", "Saint Paul", "55101", "Ramsey", 44.9537, -93.0900, "America/Chicago"],
            ["MN", "Minnesota", "Rochester", "55901", "Olmsted", 44.0121, -92.4802, "America/Chicago"],
            ["MS", "Mississippi", "Jackson", "39201", "Hinds", 32.2988, -90.1848, "America/Chicago"],
            ["MS", "Mississippi", "Gulfport", "39501", "Harrison", 30.3674, -89.0928, "America/Chicago"],
            ["MO", "Missouri", "Kansas City", "64101", "Jackson", 39.0997, -94.5786, "America/Chicago"],
            ["MO", "Missouri", "St. Louis", "63101", "St. Louis City", 38.6270, -90.1994, "America/Chicago"],
            ["MO", "Missouri", "Springfield", "65801", "Greene", 37.2090, -93.2923, "America/Chicago"],
            ["MT", "Montana", "Billings", "59101", "Yellowstone", 45.7833, -108.5007, "America/Denver"],
            ["MT", "Montana", "Missoula", "59801", "Missoula", 46.8721, -113.9940, "America/Denver"],
            ["NE", "Nebraska", "Omaha", "68101", "Douglas", 41.2565, -95.9345, "America/Chicago"],
            ["NE", "Nebraska", "Lincoln", "68501", "Lancaster", 40.8136, -96.7026, "America/Chicago"],
            ["NV", "Nevada", "Las Vegas", "89101", "Clark", 36.1699, -115.1398, "America/Los_Angeles"],
            ["NV", "Nevada", "Henderson", "89002", "Clark", 36.0395, -114.9817, "America/Los_Angeles"],
            ["NV", "Nevada", "Reno", "89501", "Washoe", 39.5296, -119.8138, "America/Los_Angeles"],
            ["NH", "New Hampshire", "Manchester", "03101", "Hillsborough", 42.9956, -71.4548, "America/New_York"],
            ["NH", "New Hampshire", "Concord", "03301", "Merrimack", 43.2081, -71.5376, "America/New_York"],
            ["NJ", "New Jersey", "Newark", "07101", "Essex", 40.7357, -74.1724, "America/New_York"],
            ["NJ", "New Jersey", "Jersey City", "07302", "Hudson", 40.7178, -74.0431, "America/New_York"],
            ["NJ", "New Jersey", "Trenton", "08601", "Mercer", 40.2171, -74.7429, "America/New_York"],
            ["NJ", "New Jersey", "Paterson", "07501", "Passaic", 40.9168, -74.1718, "America/New_York"],
            ["NM", "New Mexico", "Albuquerque", "87101", "Bernalillo", 35.0844, -106.6504, "America/Denver"],
            ["NM", "New Mexico", "Santa Fe", "87501", "Santa Fe", 35.6870, -105.9378, "America/Denver"],
            ["NY", "New York", "New York City", "10001", "New York", 40.7128, -74.0060, "America/New_York"],
            ["NY", "New York", "Buffalo", "14201", "Erie", 42.8864, -78.8784, "America/New_York"],
            ["NY", "New York", "Rochester", "14601", "Monroe", 43.1566, -77.6088, "America/New_York"],
            ["NY", "New York", "Yonkers", "10701", "Westchester", 40.9312, -73.8988, "America/New_York"],
            ["NY", "New York", "Syracuse", "13201", "Onondaga", 43.0481, -76.1474, "America/New_York"],
            ["NY", "New York", "Albany", "12201", "Albany", 42.6526, -73.7562, "America/New_York"],
            ["NC", "North Carolina", "Charlotte", "28201", "Mecklenburg", 35.2271, -80.8431, "America/New_York"],
            ["NC", "North Carolina", "Raleigh", "27601", "Wake", 35.7796, -78.6382, "America/New_York"],
            ["NC", "North Carolina", "Greensboro", "27401", "Guilford", 36.0726, -79.7920, "America/New_York"],
            ["NC", "North Carolina", "Durham", "27701", "Durham", 35.9940, -78.8986, "America/New_York"],
            ["ND", "North Dakota", "Fargo", "58102", "Cass", 46.8772, -96.7898, "America/Chicago"],
            ["ND", "North Dakota", "Bismarck", "58501", "Burleigh", 46.8083, -100.7837, "America/Chicago"],
            ["OH", "Ohio", "Columbus", "43201", "Franklin", 39.9612, -82.9988, "America/New_York"],
            ["OH", "Ohio", "Cleveland", "44101", "Cuyahoga", 41.4993, -81.6944, "America/New_York"],
            ["OH", "Ohio", "Cincinnati", "45201", "Hamilton", 39.1031, -84.5120, "America/New_York"],
            ["OH", "Ohio", "Toledo", "43601", "Lucas", 41.6639, -83.5552, "America/New_York"],
            ["OH", "Ohio", "Akron", "44301", "Summit", 41.0814, -81.5190, "America/New_York"],
            ["OK", "Oklahoma", "Oklahoma City", "73101", "Oklahoma", 35.4676, -97.5164, "America/Chicago"],
            ["OK", "Oklahoma", "Tulsa", "74101", "Tulsa", 36.1540, -95.9928, "America/Chicago"],
            ["OR", "Oregon", "Portland", "97201", "Multnomah", 45.5051, -122.6750, "America/Los_Angeles"],
            ["OR", "Oregon", "Salem", "97301", "Marion", 44.9429, -123.0351, "America/Los_Angeles"],
            ["OR", "Oregon", "Eugene", "97401", "Lane", 44.0521, -123.0868, "America/Los_Angeles"],
            ["OR", "Oregon", "Gresham", "97030", "Multnomah", 45.5001, -122.4302, "America/Los_Angeles"],
            ["OR", "Oregon", "Beaverton", "97005", "Washington", 45.4871, -122.8037, "America/Los_Angeles"],
            ["PA", "Pennsylvania", "Philadelphia", "19101", "Philadelphia", 39.9526, -75.1652, "America/New_York"],
            ["PA", "Pennsylvania", "Pittsburgh", "15201", "Allegheny", 40.4406, -79.9959, "America/New_York"],
            ["PA", "Pennsylvania", "Allentown", "18101", "Lehigh", 40.6084, -75.4902, "America/New_York"],
            ["PA", "Pennsylvania", "Erie", "16501", "Erie", 42.1292, -80.0851, "America/New_York"],
            ["RI", "Rhode Island", "Providence", "02901", "Providence", 41.8240, -71.4128, "America/New_York"],
            ["SC", "South Carolina", "Columbia", "29201", "Richland", 34.0007, -81.0348, "America/New_York"],
            ["SC", "South Carolina", "Charleston", "29401", "Charleston", 32.7765, -79.9311, "America/New_York"],
            ["SD", "South Dakota", "Sioux Falls", "57101", "Minnehaha", 43.5446, -96.7311, "America/Chicago"],
            ["SD", "South Dakota", "Rapid City", "57701", "Pennington", 44.0805, -103.2310, "America/Denver"],
            ["TN", "Tennessee", "Nashville", "37201", "Davidson", 36.1627, -86.7816, "America/Chicago"],
            ["TN", "Tennessee", "Memphis", "38101", "Shelby", 35.1495, -90.0490, "America/Chicago"],
            ["TN", "Tennessee", "Knoxville", "37901", "Knox", 35.9606, -83.9207, "America/New_York"],
            ["TN", "Tennessee", "Chattanooga", "37401", "Hamilton", 35.0456, -85.3097, "America/New_York"],
            ["TX", "Texas", "Houston", "77001", "Harris", 29.7604, -95.3698, "America/Chicago"],
            ["TX", "Texas", "San Antonio", "78201", "Bexar", 29.4241, -98.4936, "America/Chicago"],
            ["TX", "Texas", "Dallas", "75201", "Dallas", 32.7767, -96.7970, "America/Chicago"],
            ["TX", "Texas", "Austin", "73301", "Travis", 30.2672, -97.7431, "America/Chicago"],
            ["TX", "Texas", "Fort Worth", "76101", "Tarrant", 32.7555, -97.3308, "America/Chicago"],
            ["TX", "Texas", "El Paso", "79901", "El Paso", 31.7619, -106.4850, "America/Denver"],
            ["TX", "Texas", "Arlington", "76001", "Tarrant", 32.7357, -97.1081, "America/Chicago"],
            ["TX", "Texas", "Corpus Christi", "78401", "Nueces", 27.8006, -97.3964, "America/Chicago"],
            ["TX", "Texas", "Plano", "75023", "Collin", 33.0198, -96.6989, "America/Chicago"],
            ["TX", "Texas", "Laredo", "78040", "Webb", 27.5306, -99.4803, "America/Chicago"],
            ["UT", "Utah", "Salt Lake City", "84101", "Salt Lake", 40.7608, -111.8910, "America/Denver"],
            ["UT", "Utah", "West Valley City", "84119", "Salt Lake", 40.6916, -112.0010, "America/Denver"],
            ["UT", "Utah", "Provo", "84601", "Utah", 40.2338, -111.6585, "America/Denver"],
            ["VT", "Vermont", "Burlington", "05401", "Chittenden", 44.4759, -73.2121, "America/New_York"],
            ["VT", "Vermont", "Montpelier", "05601", "Washington", 44.2601, -72.5754, "America/New_York"],
            ["VA", "Virginia", "Virginia Beach", "23450", "Virginia Beach City", 36.8529, -75.9780, "America/New_York"],
            ["VA", "Virginia", "Norfolk", "23501", "Norfolk City", 36.8508, -76.2859, "America/New_York"],
            ["VA", "Virginia", "Chesapeake", "23320", "Chesapeake City", 36.7682, -76.2875, "America/New_York"],
            ["VA", "Virginia", "Richmond", "23219", "Richmond City", 37.5407, -77.4360, "America/New_York"],
            ["VA", "Virginia", "Alexandria", "22301", "Alexandria City", 38.8048, -77.0469, "America/New_York"],
            ["WA", "Washington", "Seattle", "98101", "King", 47.6062, -122.3321, "America/Los_Angeles"],
            ["WA", "Washington", "Spokane", "99201", "Spokane", 47.6588, -117.4260, "America/Los_Angeles"],
            ["WA", "Washington", "Tacoma", "98401", "Pierce", 47.2529, -122.4443, "America/Los_Angeles"],
            ["WA", "Washington", "Vancouver", "98660", "Clark", 45.6387, -122.6615, "America/Los_Angeles"],
            ["WA", "Washington", "Bellevue", "98004", "King", 47.6101, -122.2015, "America/Los_Angeles"],
            ["WV", "West Virginia", "Charleston", "25301", "Kanawha", 38.3498, -81.6326, "America/New_York"],
            ["WV", "West Virginia", "Huntington", "25701", "Cabell", 38.4193, -82.4452, "America/New_York"],
            ["WI", "Wisconsin", "Milwaukee", "53201", "Milwaukee", 43.0389, -87.9065, "America/Chicago"],
            ["WI", "Wisconsin", "Madison", "53701", "Dane", 43.0731, -89.4012, "America/Chicago"],
            ["WI", "Wisconsin", "Green Bay", "54301", "Brown", 44.5192, -88.0198, "America/Chicago"],
            ["WY", "Wyoming", "Cheyenne", "82001", "Laramie", 41.1400, -104.8202, "America/Denver"],
            ["WY", "Wyoming", "Casper", "82601", "Natrona", 42.8666, -106.3131, "America/Denver"],
            ["DC", "District of Columbia", "Washington", "20001", "District of Columbia", 38.9072, -77.0369, "America/New_York"],
            ["DC", "District of Columbia", "Washington", "20002", "District of Columbia", 38.9072, -77.0369, "America/New_York"],
        ]
        return data

    # ─── ORGANIZATIONS CRUD ──────────────────────────────────────────────────

    def get_all_organizations(self) -> List[Dict]:
        try:
            df = pd.read_excel(ORGANIZATIONS_FILE, sheet_name="Organizations")
            df = df.dropna(how="all")
            return df.to_dict(orient="records")
        except Exception as e:
            logger.error(f"Error reading organizations: {e}")
            return []

    def get_organization_by_id(self, org_id: int) -> Optional[Dict]:
        orgs = self.get_all_organizations()
        for org in orgs:
            if org.get("ID") == org_id:
                return org
        return None

    def add_organization(self, org_data: Dict) -> Dict:
        wb = openpyxl.load_workbook(ORGANIZATIONS_FILE)
        ws = wb["Organizations"]

        # Find next ID
        max_row = ws.max_row
        next_id = 1
        for row in range(2, max_row + 1):
            cell_val = ws.cell(row=row, column=1).value
            if cell_val and isinstance(cell_val, (int, float)):
                next_id = max(next_id, int(cell_val) + 1)

        org_data["ID"] = next_id
        org_data["Crawled At"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        row_data = [org_data.get(col, "") for col in ORG_COLUMNS]
        ws.append(row_data)

        # Style alternating rows
        new_row = ws.max_row
        if new_row % 2 == 0:
            fill = PatternFill(start_color="eff6ff", end_color="eff6ff", fill_type="solid")
            for col_idx in range(1, len(ORG_COLUMNS) + 1):
                ws.cell(row=new_row, column=col_idx).fill = fill

        wb.save(ORGANIZATIONS_FILE)
        org_data["ID"] = next_id
        return org_data

    def add_organizations_bulk(self, org_list: List[Dict]) -> int:
        """Bulk insert, skip duplicates by email or name"""
        existing = self.get_all_organizations()
        existing_emails = {o.get("Email", "").lower() for o in existing if o.get("Email")}
        existing_names = {o.get("Name", "").lower() for o in existing if o.get("Name")}

        added = 0
        for org in org_list:
            email = (org.get("Email") or "").lower()
            name = (org.get("Name") or "").lower()
            if email and email in existing_emails:
                continue
            if name and name in existing_names:
                continue
            self.add_organization(org)
            if email:
                existing_emails.add(email)
            if name:
                existing_names.add(name)
            added += 1
        return added

    def update_organization(self, org_id: int, org_data: Dict) -> Optional[Dict]:
        wb = openpyxl.load_workbook(ORGANIZATIONS_FILE)
        ws = wb["Organizations"]

        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=1).value == org_id:
                for col_idx, col_name in enumerate(ORG_COLUMNS, 1):
                    if col_name != "ID" and col_name in org_data:
                        ws.cell(row=row, column=col_idx).value = org_data[col_name]
                wb.save(ORGANIZATIONS_FILE)
                return self.get_organization_by_id(org_id)
        return None

    def delete_organization(self, org_id: int) -> bool:
        wb = openpyxl.load_workbook(ORGANIZATIONS_FILE)
        ws = wb["Organizations"]

        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=1).value == org_id:
                ws.delete_rows(row)
                wb.save(ORGANIZATIONS_FILE)
                return True
        return False

    # ─── LOCATIONS ───────────────────────────────────────────────────────────

    def get_all_locations(self) -> List[Dict]:
        try:
            df = pd.read_excel(LOCATIONS_FILE, sheet_name="US_Locations", dtype={"Postal Code": str})
            df = df.dropna(how="all")
            return df.to_dict(orient="records")
        except Exception as e:
            logger.error(f"Error reading locations: {e}")
            return []

    def get_states(self) -> List[Dict]:
        locs = self.get_all_locations()
        seen = set()
        states = []
        for loc in locs:
            code = loc.get("State Code")
            if code and code not in seen:
                seen.add(code)
                states.append({"code": code, "name": loc.get("State Name")})
        return sorted(states, key=lambda x: x["name"])

    def get_postal_codes_by_state(self, state_code: str) -> List[str]:
        locs = self.get_all_locations()
        return [
            str(loc["Postal Code"])
            for loc in locs
            if loc.get("State Code", "").upper() == state_code.upper()
        ]

    def export_organizations_excel(self) -> str:
        return ORGANIZATIONS_FILE
