#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any, List

class DynamicStoriesAPITester:
    def __init__(self, base_url="https://pdfreact-builder.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.created_story_ids = []

    def log_test(self, name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test_name": name,
            "success": success,
            "details": details,
            "response_data": response_data,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")
        if not success and response_data:
            print(f"    Response: {response_data}")
        print()

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, 
                 data: Dict = None, headers: Dict = None) -> tuple:
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            response_data = None
            
            try:
                response_data = response.json()
            except:
                response_data = response.text

            details = f"Status: {response.status_code} (expected {expected_status})"
            if not success:
                details += f", Response: {response_data}"

            self.log_test(name, success, details, response_data if success else None)
            return success, response_data

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, None

    def test_api_root(self):
        """Test API root endpoint"""
        return self.run_test("API Root", "GET", "", 200)

    def test_get_stories_empty(self):
        """Test getting stories when database is empty"""
        success, response = self.run_test("Get Stories (Empty)", "GET", "stories", 200)
        if success and isinstance(response, list):
            self.log_test("Stories Response Format", True, f"Returned {len(response)} stories")
            return True, response
        else:
            self.log_test("Stories Response Format", False, "Response is not a list")
            return False, None

    def test_create_story_valid(self):
        """Test creating a valid story"""
        story_data = {
            "title": "Test Story for Fintech Features",
            "image_url": "https://example.com/fintech-image.jpg",
            "description": "Learn about our new student loan features that help you manage your finances better.",
            "cta_text": "Learn More",
            "cta_url": "/features/student-loans",
            "cta_type": "internal"
        }
        
        success, response = self.run_test("Create Valid Story", "POST", "stories", 200, story_data)
        if success and response and 'id' in response:
            self.created_story_ids.append(response['id'])
            self.log_test("Story Creation Response", True, f"Created story with ID: {response['id']}")
            return True, response
        else:
            self.log_test("Story Creation Response", False, "No ID in response")
            return False, None

    def test_create_story_external_cta(self):
        """Test creating a story with external CTA"""
        story_data = {
            "title": "External Resource Story",
            "description": "Check out this external resource for financial education.",
            "cta_text": "Visit Site",
            "cta_url": "https://example.com/financial-education",
            "cta_type": "external"
        }
        
        success, response = self.run_test("Create Story (External CTA)", "POST", "stories", 200, story_data)
        if success and response and 'id' in response:
            self.created_story_ids.append(response['id'])
            return True, response
        return False, None

    def test_create_story_invalid_data(self):
        """Test creating story with invalid data"""
        invalid_stories = [
            {
                "data": {"title": "", "description": "Test", "cta_text": "Click", "cta_url": "/test", "cta_type": "internal"},
                "name": "Empty Title"
            },
            {
                "data": {"title": "Test", "description": "", "cta_text": "Click", "cta_url": "/test", "cta_type": "internal"},
                "name": "Empty Description"
            },
            {
                "data": {"title": "Test", "description": "Test", "cta_text": "", "cta_url": "/test", "cta_type": "internal"},
                "name": "Empty CTA Text"
            },
            {
                "data": {"title": "Test", "description": "Test", "cta_text": "Click", "cta_url": "", "cta_type": "internal"},
                "name": "Empty CTA URL"
            },
            {
                "data": {"title": "Test", "description": "Test", "cta_text": "Click", "cta_url": "invalid-url", "cta_type": "external"},
                "name": "Invalid External URL"
            },
            {
                "data": {"title": "Test", "description": "Test", "cta_text": "Click", "cta_url": "invalid-path", "cta_type": "internal"},
                "name": "Invalid Internal Path"
            }
        ]
        
        for invalid_story in invalid_stories:
            success, _ = self.run_test(f"Create Invalid Story ({invalid_story['name']})", 
                                     "POST", "stories", 422, invalid_story['data'])

    def test_get_story_by_id(self, story_id: str):
        """Test getting a specific story by ID"""
        success, response = self.run_test("Get Story by ID", "GET", f"stories/{story_id}", 200)
        if success and response and response.get('id') == story_id:
            self.log_test("Story ID Match", True, f"Retrieved correct story: {story_id}")
            return True, response
        else:
            self.log_test("Story ID Match", False, "Story ID doesn't match")
            return False, None

    def test_get_nonexistent_story(self):
        """Test getting a non-existent story"""
        fake_id = "non-existent-story-id"
        return self.run_test("Get Non-existent Story", "GET", f"stories/{fake_id}", 404)

    def test_update_story(self, story_id: str):
        """Test updating an existing story"""
        update_data = {
            "title": "Updated Test Story Title",
            "description": "This story has been updated with new information about our fintech services."
        }
        
        success, response = self.run_test("Update Story", "PUT", f"stories/{story_id}", 200, update_data)
        if success and response:
            # Verify the update
            if response.get('title') == update_data['title']:
                self.log_test("Story Update Verification", True, "Title updated correctly")
                return True, response
            else:
                self.log_test("Story Update Verification", False, "Title not updated")
        return False, None

    def test_update_nonexistent_story(self):
        """Test updating a non-existent story"""
        fake_id = "non-existent-story-id"
        update_data = {"title": "Updated Title"}
        return self.run_test("Update Non-existent Story", "PUT", f"stories/{fake_id}", 404, update_data)

    def test_delete_story(self, story_id: str):
        """Test deleting a story"""
        success, response = self.run_test("Delete Story", "DELETE", f"stories/{story_id}", 200)
        if success:
            # Verify deletion by trying to get the story
            verify_success, _ = self.run_test("Verify Story Deletion", "GET", f"stories/{story_id}", 404)
            return verify_success
        return False

    def test_delete_nonexistent_story(self):
        """Test deleting a non-existent story"""
        fake_id = "non-existent-story-id"
        return self.run_test("Delete Non-existent Story", "DELETE", f"stories/{fake_id}", 404)

    def test_get_stories_with_data(self):
        """Test getting stories when database has data"""
        success, response = self.run_test("Get Stories (With Data)", "GET", "stories", 200)
        if success and isinstance(response, list) and len(response) > 0:
            self.log_test("Stories List Populated", True, f"Found {len(response)} stories")
            # Verify story structure
            first_story = response[0]
            required_fields = ['id', 'title', 'description', 'cta_text', 'cta_url', 'cta_type', 'created_at', 'updated_at']
            missing_fields = [field for field in required_fields if field not in first_story]
            
            if not missing_fields:
                self.log_test("Story Structure Validation", True, "All required fields present")
            else:
                self.log_test("Story Structure Validation", False, f"Missing fields: {missing_fields}")
            
            return True, response
        else:
            self.log_test("Stories List Populated", False, "No stories found or invalid response")
            return False, None

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Dynamic Stories API Tests")
        print("=" * 50)
        
        # Test API connectivity
        self.test_api_root()
        
        # Test getting stories (should be empty initially)
        self.test_get_stories_empty()
        
        # Test story creation
        success1, story1 = self.test_create_story_valid()
        success2, story2 = self.test_create_story_external_cta()
        
        # Test invalid story creation
        self.test_create_story_invalid_data()
        
        # Test getting stories with data
        self.test_get_stories_with_data()
        
        # Test individual story operations if we have created stories
        if success1 and story1:
            story_id = story1['id']
            self.test_get_story_by_id(story_id)
            self.test_update_story(story_id)
            # Don't delete the first story yet, keep it for frontend testing
        
        if success2 and story2:
            # Delete the second story to test deletion
            self.test_delete_story(story2['id'])
        
        # Test operations on non-existent stories
        self.test_get_nonexistent_story()
        self.test_update_nonexistent_story()
        self.test_delete_nonexistent_story()
        
        # Print summary
        print("=" * 50)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print(f"❌ {self.tests_run - self.tests_passed} tests failed")
            return 1

    def get_test_report(self):
        """Get detailed test report"""
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "failed_tests": self.tests_run - self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "test_results": self.test_results,
            "created_story_ids": self.created_story_ids
        }

def main():
    """Main test execution"""
    tester = DynamicStoriesAPITester()
    exit_code = tester.run_all_tests()
    
    # Save detailed report
    report = tester.get_test_report()
    with open('/app/backend_test_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: /app/backend_test_report.json")
    return exit_code

if __name__ == "__main__":
    sys.exit(main())