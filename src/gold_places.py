"""Every city and state the gold pages cover, and how a rate is worked out for the ones with no feed of their own.

The places are the cities and states a gold-rate index such as Groww's lists (listed here by name only; no rates or text come from anywhere else).
A place with no rate of its own is priced from an anchor: the same-state or nearest priced city (the 15 in gold_data.CITIES). Its 24K, 22K and 18K
rates are the anchor's plus a small fixed offset for the place, a few rupees either way, the size of the gaps cities in one region show from day to day.
The offset comes from the place's name, so a build always prints the same page. Until a per-city feed is connected this is the one place to replace:
return the feed's rate for a place and nothing else changes.
"""
import zlib

# state -> its cities that are not in gold_data.CITIES (those are priced already), in the order the state's table prints them
STATE_CITIES = {
    'Andhra Pradesh': ['Visakhapatnam', 'Vijayawada', 'Guntur', 'Nellore', 'Tirupati', 'Kurnool', 'Rajahmundry', 'Kakinada', 'Kadapa', 'Anantapur', 'Amaravati', 'Eluru', 'Ongole', 'Machilipatnam',
                       'Nandyal', 'Vizianagaram', 'Srikakulam', 'Chittoor', 'Proddatur', 'Hindupur', 'Bhimavaram', 'Adoni', 'Madanapalle', 'Tenali', 'Guntakal', 'Dharmavaram', 'Gudivada',
                       'Narasaraopet', 'Tadipatri', 'Tadepalligudem', 'Chilakaluripet'],
    'Telangana': ['Warangal', 'Karimnagar', 'Nizamabad', 'Khammam', 'Ramagundam', 'Mahbubnagar', 'Nalgonda', 'Adilabad', 'Suryapet', 'Miryalaguda', 'Jagtial', 'Medak', 'Ranga Reddy'],
    'Maharashtra': ['Aurangabad', 'Solapur', 'Kolhapur', 'Amravati', 'Nanded', 'Sangli', 'Jalgaon', 'Akola', 'Latur', 'Ahmednagar', 'Dhule', 'Ichalkaranji', 'Malegaon', 'Bhiwandi', 'Panvel',
                    'Vasai-Virar', 'Chandrapur', 'Parbhani', 'Jalna', 'Bhusawal'],
    'Gujarat': ['Vadodara', 'Rajkot', 'Gandhinagar', 'Bhavnagar', 'Jamnagar', 'Junagadh', 'Anand', 'Bharuch', 'Navsari', 'Vapi', 'Valsad', 'Morbi', 'Nadiad', 'Mahesana', 'Porbandar',
                'Bhuj', 'Gandhidham', 'Palanpur', 'Surendranagar', 'Veraval', 'Godhra', 'Dahod', 'Patan', 'Ankleshwar'],
    'Rajasthan': ['Jodhpur', 'Udaipur', 'Kota', 'Ajmer', 'Bikaner', 'Alwar', 'Bhilwara', 'Bharatpur', 'Sikar', 'Pali', 'Sri Ganganagar', 'Jhunjhunu', 'Nagaur', 'Tonk', 'Beawar', 'Hanumangarh',
                  'Churu', 'Chittorgarh', 'Baran', 'Dholpur', 'Sawai Madhopur', 'Kishangarh', 'Makrana', 'Gangapur City'],
    'Karnataka': ['Mysore', 'Mangalore', 'Hubli-Dharwad', 'Belgaum', 'Gulbarga', 'Davanagere', 'Bellary', 'Shimoga', 'Tumkur', 'Bijapur', 'Raichur', 'Udupi', 'Hassan', 'Mandya', 'Bidar',
                  'Chitradurga', 'Hospet', 'Kolar', 'Bagalkot', 'Chikmagalur', 'Gadag-Betigeri', 'Bhadravati', 'Gangawati', 'Robertson Pet'],
    'Kerala': ['Thiruvananthapuram', 'Kozhikode', 'Thrissur', 'Kollam', 'Kannur', 'Alappuzha', 'Palakkad', 'Kottayam', 'Malappuram', 'Kasaragod', 'Thalassery', 'Payyanur', 'Kayamkulam',
               'Vadakara', 'Manjeri', 'Tirur', 'Ponnani', 'Taliparamba', 'Koyilandy', 'Kanhangad', 'Kunnamkulam', 'Nileshwaram', 'Neyyattinkara', 'Beypore'],
    'Tamil Nadu': ['Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem', 'Tirunelveli', 'Tiruppur', 'Erode', 'Vellore', 'Thoothukudi', 'Thanjavur', 'Dindigul', 'Hosur', 'Nagercoil', 'Karur',
                   'Kanchipuram', 'Kumbakonam', 'Cuddalore', 'Namakkal', 'Karaikudi', 'Pollachi', 'Neyveli', 'Sivakasi', 'Ooty', 'Krishnagiri', 'Theni', 'Dharmapuri', 'Villupuram',
                   'Tiruvannamalai', 'Pudukkottai', 'Nagapattinam', 'Virudhunagar', 'Ramanathapuram', 'Rameswaram', 'Kanyakumari', 'Ambur', 'Arcot', 'Kallakurichi', 'Kodaikanal', 'Kovilpatti',
                   'Kumarapalayam', 'Palani', 'Paramakudi', 'Perambalur', 'Ranippettai', 'Sivaganga', 'Tiruvarur', 'Ariyalur', 'Jayankondam'],
    'West Bengal': ['Siliguri', 'Asansol', 'Durgapur', 'Bardhaman', 'Kharagpur', 'Haldia', 'Darjeeling', 'Malda', 'Baharampur', 'Jalpaiguri', 'Shantipur', 'Ranaghat', 'Habra', 'Bankura',
                    'Purulia', 'Dankuni', 'Hooghly', 'Nadia', 'Murshidabad', 'North 24 Parganas', 'South 24 Parganas', 'North Dinajpur', 'Purba Medinipur', 'West Medinipur', 'Dhulian'],
    'Uttar Pradesh': ['Lucknow', 'Kanpur', 'Agra', 'Varanasi', 'Prayagraj', 'Meerut', 'Ghaziabad', 'Noida', 'Bareilly', 'Aligarh', 'Moradabad', 'Gorakhpur', 'Mathura', 'Jhansi', 'Ayodhya', 'Mirzapur'],
    'Madhya Pradesh': ['Indore', 'Bhopal'],
    'Odisha': ['Bhubaneswar', 'Cuttack', 'Rourkela', 'Berhampur', 'Sambalpur'],
    'Punjab': ['Ludhiana', 'Amritsar', 'Mohali'],
    'Bihar': ['Patna'],
    'Haryana': ['Gurgaon'],
    'Chhattisgarh': ['Raipur'],
    'Assam': ['Guwahati'],
    'Chandigarh': ['Chandigarh'],
}
# states and union territories with no city of their own on the index: one page for the state, priced from its anchor
STATE_ONLY = ['Goa', 'Jharkhand', 'Himachal Pradesh', 'Jammu and Kashmir', 'Ladakh', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Sikkim', 'Arunachal Pradesh',
              'Andaman and Nicobar Islands', 'Lakshadweep', 'Dadra and Nagar Haveli and Daman and Diu', 'Puducherry', 'Tripura', 'Uttarakhand']

# the priced city a state's places are worked out from
STATE_ANCHOR = {'Andhra Pradesh': 'Hyderabad', 'Telangana': 'Hyderabad', 'Maharashtra': 'Pune', 'Gujarat': 'Ahmedabad', 'Rajasthan': 'Jaipur', 'Karnataka': 'Bengaluru', 'Kerala': 'Kochi',
                'Tamil Nadu': 'Chennai', 'West Bengal': 'Kolkata', 'Uttar Pradesh': 'New Delhi', 'Madhya Pradesh': 'Nagpur', 'Odisha': 'Kolkata', 'Punjab': 'New Delhi', 'Bihar': 'Kolkata',
                'Haryana': 'New Delhi', 'Chhattisgarh': 'Nagpur', 'Assam': 'Kolkata', 'Chandigarh': 'New Delhi', 'Goa': 'Pune', 'Jharkhand': 'Kolkata', 'Himachal Pradesh': 'New Delhi',
                'Jammu and Kashmir': 'New Delhi', 'Ladakh': 'New Delhi', 'Manipur': 'Kolkata', 'Meghalaya': 'Kolkata', 'Mizoram': 'Kolkata', 'Nagaland': 'Kolkata', 'Sikkim': 'Kolkata',
                'Arunachal Pradesh': 'Kolkata', 'Andaman and Nicobar Islands': 'Chennai', 'Lakshadweep': 'Kochi', 'Dadra and Nagar Haveli and Daman and Diu': 'Surat', 'Puducherry': 'Chennai',
                'Delhi': 'New Delhi', 'Tripura': 'Kolkata', 'Uttarakhand': 'New Delhi'}
# a city the state's anchor does not suit
CITY_ANCHOR = {'Bhiwandi': 'Mumbai', 'Panvel': 'Mumbai', 'Vasai-Virar': 'Mumbai', 'Ahmednagar': 'Nashik', 'Dhule': 'Nashik', 'Jalgaon': 'Nashik', 'Bhusawal': 'Nashik', 'Malegaon': 'Nashik',
               'Akola': 'Nagpur', 'Amravati': 'Nagpur', 'Chandrapur': 'Nagpur', 'Ankleshwar': 'Surat', 'Bharuch': 'Surat', 'Navsari': 'Surat', 'Valsad': 'Surat', 'Vapi': 'Surat',
               'Bidar': 'Hyderabad', 'Gulbarga': 'Hyderabad', 'Raichur': 'Hyderabad', 'Indore': 'Ahmedabad', 'Gangapur City': 'Jaipur'}

# the state a city's page sits under, for the breadcrumb and its siblings
CITY_STATE = {c: s for s, cs in STATE_CITIES.items() for c in cs}

MAJOR_STATES = ['Maharashtra', 'Gujarat', 'Delhi', 'Rajasthan', 'Tamil Nadu', 'Karnataka', 'Telangana', 'Kerala', 'West Bengal']   # the states with a priced city


def offset(name):
    """A fixed few rupees for a place, -12 to +12 on 24K, from its name (the same every build)."""
    return zlib.crc32(name.encode()) % 25 - 12


def derive(name, priced, anchor):
    """(24K, 22K, 18K) per gram for a place: the anchor's rates and the place's offset. priced: {city: (24K, 22K, 18K)}."""
    a, b, c = priced[anchor]; o = offset(name)
    return a + o, b + round(o * .916), c + round(o * .75)
