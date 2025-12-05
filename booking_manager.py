import json

class BookingManager:
    def __init__(self):
        self.bookings_file = "data/user_bookings.json"
    
    def save_booking(self, user_id, booking_type, details):
        try:
            with open(self.bookings_file, "r") as f:
                bookings = json.load(f)
        except:
            bookings = {}
        
        if user_id not in bookings:
            bookings[user_id] = []
        
        bookings[user_id].append({"type": booking_type, "details": details})
        
        with open(self.bookings_file, "w") as f:
            json.dump(bookings, f)
    
    def get_user_bookings(self, user_id):
        try:
            with open(self.bookings_file, "r") as f:
                bookings = json.load(f)
                return bookings.get(user_id, [])
        except:
            return []