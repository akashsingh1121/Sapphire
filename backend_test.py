#!/usr/bin/env python3
"""
Backend API Testing for Acuiti Labs Sapphire Mobile App
Tests all backend endpoints for the mobile knowledge hub
"""

import requests
import json
import sys
from datetime import datetime

# Use the frontend environment variable for backend URL
BACKEND_URL = "https://mobile-briefcase.preview.emergentagent.com/api"

class AcuitiLabsAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.test_results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
        
    def log_result(self, test_name, success, message="", response_data=None):
        """Log test results"""
        if success:
            self.test_results["passed"] += 1
            print(f"✅ {test_name}: PASSED")
            if message:
                print(f"   {message}")
        else:
            self.test_results["failed"] += 1
            error_msg = f"❌ {test_name}: FAILED - {message}"
            print(error_msg)
            self.test_results["errors"].append(error_msg)
            if response_data:
                print(f"   Response: {response_data}")
    
    def test_root_endpoint(self):
        """Test the root API endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "Acuiti Labs Sapphire API" in data["message"]:
                    self.log_result("Root Endpoint", True, f"Message: {data['message']}")
                    return True
                else:
                    self.log_result("Root Endpoint", False, f"Unexpected response format: {data}")
            else:
                self.log_result("Root Endpoint", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("Root Endpoint", False, f"Exception: {str(e)}")
        return False
    
    def test_seed_data(self):
        """Test seeding the database with initial data"""
        try:
            response = self.session.post(f"{self.base_url}/seed-data")
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "seeded successfully" in data["message"]:
                    self.log_result("Seed Data", True, f"Database seeded: {data['message']}")
                    return True
                else:
                    self.log_result("Seed Data", False, f"Unexpected response: {data}")
            else:
                self.log_result("Seed Data", False, f"Status code: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Seed Data", False, f"Exception: {str(e)}")
        return False
    
    def test_narratives_endpoints(self):
        """Test narratives endpoints"""
        # Test GET all narratives
        try:
            response = self.session.get(f"{self.base_url}/narratives")
            if response.status_code == 200:
                narratives = response.json()
                if isinstance(narratives, list) and len(narratives) > 0:
                    self.log_result("GET Narratives", True, f"Retrieved {len(narratives)} narratives")
                    
                    # Test specific narrative by ID
                    first_narrative = narratives[0]
                    if "id" in first_narrative:
                        narrative_id = first_narrative["id"]
                        detail_response = self.session.get(f"{self.base_url}/narratives/{narrative_id}")
                        if detail_response.status_code == 200:
                            narrative_detail = detail_response.json()
                            if narrative_detail.get("id") == narrative_id:
                                self.log_result("GET Narrative by ID", True, f"Retrieved narrative: {narrative_detail.get('title', 'N/A')}")
                            else:
                                self.log_result("GET Narrative by ID", False, "ID mismatch in response")
                        else:
                            self.log_result("GET Narrative by ID", False, f"Status code: {detail_response.status_code}")
                    
                    # Test category filtering
                    category_response = self.session.get(f"{self.base_url}/narratives?category=elevator_pitch")
                    if category_response.status_code == 200:
                        filtered_narratives = category_response.json()
                        if isinstance(filtered_narratives, list):
                            self.log_result("GET Narratives by Category", True, f"Retrieved {len(filtered_narratives)} elevator pitch narratives")
                        else:
                            self.log_result("GET Narratives by Category", False, "Invalid response format")
                    else:
                        self.log_result("GET Narratives by Category", False, f"Status code: {category_response.status_code}")
                        
                else:
                    self.log_result("GET Narratives", False, "No narratives returned or invalid format")
            else:
                self.log_result("GET Narratives", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("GET Narratives", False, f"Exception: {str(e)}")
    
    def test_services_endpoints(self):
        """Test services endpoints"""
        try:
            response = self.session.get(f"{self.base_url}/services")
            if response.status_code == 200:
                services = response.json()
                if isinstance(services, list) and len(services) > 0:
                    self.log_result("GET Services", True, f"Retrieved {len(services)} services")
                    
                    # Verify expected services exist
                    service_names = [s.get("name", "") for s in services]
                    expected_services = ["SAP BRIM Implementation", "Quote-to-Cash (Q2C) Transformation", "SAP CPQ", "Subscription Billing"]
                    found_services = [name for name in expected_services if any(name in sname for sname in service_names)]
                    
                    if len(found_services) >= 3:
                        self.log_result("Services Content Verification", True, f"Found expected services: {found_services}")
                    else:
                        self.log_result("Services Content Verification", False, f"Missing expected services. Found: {service_names}")
                    
                    # Test specific service by ID
                    first_service = services[0]
                    if "id" in first_service:
                        service_id = first_service["id"]
                        detail_response = self.session.get(f"{self.base_url}/services/{service_id}")
                        if detail_response.status_code == 200:
                            service_detail = detail_response.json()
                            if "key_features" in service_detail and isinstance(service_detail["key_features"], list):
                                self.log_result("GET Service by ID", True, f"Retrieved service with {len(service_detail['key_features'])} key features")
                            else:
                                self.log_result("GET Service by ID", False, "Missing or invalid key_features")
                        else:
                            self.log_result("GET Service by ID", False, f"Status code: {detail_response.status_code}")
                else:
                    self.log_result("GET Services", False, "No services returned or invalid format")
            else:
                self.log_result("GET Services", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("GET Services", False, f"Exception: {str(e)}")
    
    def test_products_endpoints(self):
        """Test products endpoints"""
        try:
            response = self.session.get(f"{self.base_url}/products")
            if response.status_code == 200:
                products = response.json()
                if isinstance(products, list) and len(products) > 0:
                    self.log_result("GET Products", True, f"Retrieved {len(products)} products/accelerators")
                    
                    # Test specific product by ID
                    first_product = products[0]
                    if "id" in first_product:
                        product_id = first_product["id"]
                        detail_response = self.session.get(f"{self.base_url}/products/{product_id}")
                        if detail_response.status_code == 200:
                            product_detail = detail_response.json()
                            has_differentiators = "differentiators" in product_detail and isinstance(product_detail["differentiators"], list)
                            has_use_cases = "use_cases" in product_detail and isinstance(product_detail["use_cases"], list)
                            
                            if has_differentiators and has_use_cases:
                                self.log_result("GET Product by ID", True, f"Retrieved product with differentiators and use cases")
                            else:
                                self.log_result("GET Product by ID", False, "Missing differentiators or use_cases")
                        else:
                            self.log_result("GET Product by ID", False, f"Status code: {detail_response.status_code}")
                else:
                    self.log_result("GET Products", False, "No products returned or invalid format")
            else:
                self.log_result("GET Products", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("GET Products", False, f"Exception: {str(e)}")
    
    def test_clients_endpoints(self):
        """Test clients endpoints"""
        try:
            response = self.session.get(f"{self.base_url}/clients")
            if response.status_code == 200:
                clients = response.json()
                if isinstance(clients, list) and len(clients) > 0:
                    self.log_result("GET Clients", True, f"Retrieved {len(clients)} clients")
                    
                    # Test industry filtering
                    telecom_response = self.session.get(f"{self.base_url}/clients?industry=Telecommunications")
                    if telecom_response.status_code == 200:
                        telecom_clients = telecom_response.json()
                        if isinstance(telecom_clients, list):
                            self.log_result("GET Clients by Industry", True, f"Retrieved {len(telecom_clients)} telecommunications clients")
                        else:
                            self.log_result("GET Clients by Industry", False, "Invalid response format")
                    else:
                        self.log_result("GET Clients by Industry", False, f"Status code: {telecom_response.status_code}")
                    
                    # Test specific client by ID
                    first_client = clients[0]
                    if "id" in first_client:
                        client_id = first_client["id"]
                        detail_response = self.session.get(f"{self.base_url}/clients/{client_id}")
                        if detail_response.status_code == 200:
                            client_detail = detail_response.json()
                            if "services_provided" in client_detail and isinstance(client_detail["services_provided"], list):
                                self.log_result("GET Client by ID", True, f"Retrieved client with services provided")
                            else:
                                self.log_result("GET Client by ID", False, "Missing services_provided")
                        else:
                            self.log_result("GET Client by ID", False, f"Status code: {detail_response.status_code}")
                else:
                    self.log_result("GET Clients", False, "No clients returned or invalid format")
            else:
                self.log_result("GET Clients", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("GET Clients", False, f"Exception: {str(e)}")
    
    def test_event_messages_endpoints(self):
        """Test event messages endpoints"""
        try:
            response = self.session.get(f"{self.base_url}/event-messages")
            if response.status_code == 200:
                messages = response.json()
                if isinstance(messages, list) and len(messages) > 0:
                    self.log_result("GET Event Messages", True, f"Retrieved {len(messages)} event messages")
                    
                    # Verify priority sorting (high priority should come first)
                    priorities = [msg.get("priority", "") for msg in messages[:3]]
                    if "high" in priorities[:2]:
                        self.log_result("Event Messages Priority Sorting", True, "Messages appear to be sorted by priority")
                    else:
                        self.log_result("Event Messages Priority Sorting", False, f"Priority sorting issue. First 3 priorities: {priorities}")
                    
                    # Test specific message by ID
                    first_message = messages[0]
                    if "id" in first_message:
                        message_id = first_message["id"]
                        detail_response = self.session.get(f"{self.base_url}/event-messages/{message_id}")
                        if detail_response.status_code == 200:
                            message_detail = detail_response.json()
                            if message_detail.get("id") == message_id:
                                self.log_result("GET Event Message by ID", True, f"Retrieved message: {message_detail.get('title', 'N/A')}")
                            else:
                                self.log_result("GET Event Message by ID", False, "ID mismatch in response")
                        else:
                            self.log_result("GET Event Message by ID", False, f"Status code: {detail_response.status_code}")
                else:
                    self.log_result("GET Event Messages", False, "No event messages returned or invalid format")
            else:
                self.log_result("GET Event Messages", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_result("GET Event Messages", False, f"Exception: {str(e)}")
    
    def test_search_functionality(self):
        """Test search functionality across all content types"""
        search_queries = [
            ("subscription", "Should find subscription-related content"),
            ("brim", "Should find SAP BRIM related content"),
            ("telecom", "Should find telecommunications clients and content"),
            ("analytics", "Should find analytics dashboard and related content")
        ]
        
        for query, description in search_queries:
            try:
                response = self.session.get(f"{self.base_url}/search?q={query}")
                if response.status_code == 200:
                    results = response.json()
                    expected_keys = ["narratives", "services", "products", "clients", "event_messages"]
                    
                    if all(key in results for key in expected_keys):
                        total_results = sum(len(results[key]) for key in expected_keys)
                        if total_results > 0:
                            self.log_result(f"Search '{query}'", True, f"Found {total_results} results across all content types")
                            
                            # Verify case insensitivity by checking if results contain the query term
                            found_in_content = False
                            for content_type in expected_keys:
                                for item in results[content_type]:
                                    item_text = json.dumps(item).lower()
                                    if query.lower() in item_text:
                                        found_in_content = True
                                        break
                                if found_in_content:
                                    break
                            
                            if found_in_content:
                                self.log_result(f"Search '{query}' Content Relevance", True, "Results contain search term")
                            else:
                                self.log_result(f"Search '{query}' Content Relevance", False, "Results don't seem to contain search term")
                        else:
                            self.log_result(f"Search '{query}'", False, "No results found")
                    else:
                        missing_keys = [key for key in expected_keys if key not in results]
                        self.log_result(f"Search '{query}'", False, f"Missing result categories: {missing_keys}")
                else:
                    self.log_result(f"Search '{query}'", False, f"Status code: {response.status_code}")
            except Exception as e:
                self.log_result(f"Search '{query}'", False, f"Exception: {str(e)}")
    
    def test_favorites_functionality(self):
        """Test favorites management endpoints"""
        # First, get some content to favorite
        try:
            narratives_response = self.session.get(f"{self.base_url}/narratives")
            if narratives_response.status_code != 200:
                self.log_result("Favorites Setup", False, "Could not retrieve narratives for favorites testing")
                return
            
            narratives = narratives_response.json()
            if not narratives:
                self.log_result("Favorites Setup", False, "No narratives available for favorites testing")
                return
            
            test_item_id = narratives[0]["id"]
            test_item_type = "narrative"
            
            # Test adding a favorite
            favorite_data = {
                "item_id": test_item_id,
                "item_type": test_item_type
            }
            
            add_response = self.session.post(f"{self.base_url}/favorites", json=favorite_data)
            if add_response.status_code == 200:
                add_result = add_response.json()
                if "message" in add_result and ("Added to favorites" in add_result["message"] or "Already favorited" in add_result["message"]):
                    self.log_result("POST Favorites", True, f"Favorite added: {add_result['message']}")
                    
                    # Test getting favorites
                    get_response = self.session.get(f"{self.base_url}/favorites")
                    if get_response.status_code == 200:
                        favorites = get_response.json()
                        if isinstance(favorites, list):
                            # Check if our favorite is in the list
                            found_favorite = any(f.get("item_id") == test_item_id for f in favorites)
                            if found_favorite:
                                self.log_result("GET Favorites", True, f"Retrieved {len(favorites)} favorites, including our test favorite")
                            else:
                                self.log_result("GET Favorites", False, "Test favorite not found in favorites list")
                        else:
                            self.log_result("GET Favorites", False, "Invalid favorites response format")
                    else:
                        self.log_result("GET Favorites", False, f"Status code: {get_response.status_code}")
                    
                    # Test duplicate prevention by adding the same favorite again
                    duplicate_response = self.session.post(f"{self.base_url}/favorites", json=favorite_data)
                    if duplicate_response.status_code == 200:
                        duplicate_result = duplicate_response.json()
                        if "Already favorited" in duplicate_result.get("message", ""):
                            self.log_result("Favorites Duplicate Prevention", True, "Duplicate favorite properly handled")
                        else:
                            self.log_result("Favorites Duplicate Prevention", False, f"Unexpected duplicate response: {duplicate_result}")
                    else:
                        self.log_result("Favorites Duplicate Prevention", False, f"Status code: {duplicate_response.status_code}")
                    
                    # Test removing a favorite
                    delete_response = self.session.delete(f"{self.base_url}/favorites/{test_item_id}")
                    if delete_response.status_code == 200:
                        delete_result = delete_response.json()
                        if "Removed from favorites" in delete_result.get("message", ""):
                            self.log_result("DELETE Favorites", True, "Favorite successfully removed")
                        else:
                            self.log_result("DELETE Favorites", False, f"Unexpected delete response: {delete_result}")
                    else:
                        self.log_result("DELETE Favorites", False, f"Status code: {delete_response.status_code}")
                        
                else:
                    self.log_result("POST Favorites", False, f"Unexpected response: {add_result}")
            else:
                self.log_result("POST Favorites", False, f"Status code: {add_response.status_code}, Response: {add_response.text}")
                
        except Exception as e:
            self.log_result("Favorites Functionality", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print(f"🚀 Starting Acuiti Labs Sapphire Backend API Tests")
        print(f"📍 Backend URL: {self.base_url}")
        print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        # Test in logical order
        print("\n📋 Testing Basic Connectivity...")
        self.test_root_endpoint()
        
        print("\n🌱 Testing Database Seeding...")
        self.test_seed_data()
        
        print("\n📖 Testing Narratives Endpoints...")
        self.test_narratives_endpoints()
        
        print("\n🔧 Testing Services Endpoints...")
        self.test_services_endpoints()
        
        print("\n📦 Testing Products Endpoints...")
        self.test_products_endpoints()
        
        print("\n🏢 Testing Clients Endpoints...")
        self.test_clients_endpoints()
        
        print("\n📢 Testing Event Messages Endpoints...")
        self.test_event_messages_endpoints()
        
        print("\n🔍 Testing Search Functionality...")
        self.test_search_functionality()
        
        print("\n⭐ Testing Favorites Functionality...")
        self.test_favorites_functionality()
        
        # Print summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        print(f"✅ Passed: {self.test_results['passed']}")
        print(f"❌ Failed: {self.test_results['failed']}")
        print(f"📈 Success Rate: {(self.test_results['passed'] / (self.test_results['passed'] + self.test_results['failed']) * 100):.1f}%")
        
        if self.test_results['errors']:
            print(f"\n🚨 FAILED TESTS:")
            for error in self.test_results['errors']:
                print(f"   {error}")
        
        print(f"\n⏰ Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return self.test_results['failed'] == 0

if __name__ == "__main__":
    tester = AcuitiLabsAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)