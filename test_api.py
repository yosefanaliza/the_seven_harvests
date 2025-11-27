"""
Test script for the Seven Harvests API.
Demonstrates all endpoints with sample data.
"""
import requests
import json

BASE_URL = "http://localhost:5000"


def print_response(title: str, response: requests.Response):
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def test_health():
    """Test health check endpoint."""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)


def test_root():
    """Test root endpoint."""
    response = requests.get(f"{BASE_URL}/")
    print_response("System Information", response)


def test_initialize_schema():
    """Test database schema initialization."""
    response = requests.post(f"{BASE_URL}/initializeScheme")
    print_response("Initialize Database Schema", response)


def test_assign_with_csv():
    """Test CSV upload and soldier assignment."""
    csv_file_path = "csv/soldiers.csv"
    
    with open(csv_file_path, 'rb') as f:
        files = {'file': ('soldiers.csv', f, 'text/csv')}
        response = requests.post(f"{BASE_URL}/assignWithCsv", files=files)
    
    print_response("Assign Soldiers from CSV", response)
    
    # Return summary for further tests
    if response.status_code == 200:
        return response.json()
    return None


def test_space_report():
    """Test space occupancy report."""
    response = requests.get(f"{BASE_URL}/space")
    print_response("Dormitory Space Report", response)


def test_waiting_list():
    """Test waiting list endpoint."""
    response = requests.get(f"{BASE_URL}/waitingList")
    print_response("Waiting List", response)


def test_search_soldier(personal_id: str):
    """Test soldier search by ID."""
    response = requests.get(f"{BASE_URL}/search", params={"personal_id": personal_id})
    print_response(f"Search for Soldier {personal_id}", response)


def run_all_tests():
    """Run all API tests in sequence."""
    print("\n" + "="*60)
    print("SEVEN HARVESTS API TEST SUITE")
    print("="*60)
    
    try:
        # Test 1: Health check
        test_health()
        
        # Test 2: System info
        test_root()
        
        # Test 3: Initialize database
        test_initialize_schema()
        
        # Test 4: Assign soldiers
        assignment_result = test_assign_with_csv()
        
        # Test 5: Space report
        test_space_report()
        
        # Test 6: Waiting list
        test_waiting_list()
        
        # Test 7: Search for specific soldiers
        if assignment_result and 'soldiers' in assignment_result:
            # Search for first assigned soldier
            for soldier in assignment_result['soldiers'][:3]:
                test_search_soldier(soldier['personal_id'])
                break
        
        # Test 8: Search for a soldier that should be assigned (close to base)
        test_search_soldier("80012345")
        
        # Test 9: Search for a soldier that might be waiting (far from base)
        test_search_soldier("80002345")
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to API server.")
        print("Please make sure the server is running with: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


if __name__ == "__main__":
    run_all_tests()
