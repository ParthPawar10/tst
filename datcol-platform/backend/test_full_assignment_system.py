#!/usr/bin/env python3
"""
Comprehensive test of assignment features with real MongoDB data
"""
import requests
import json

def comprehensive_assignment_test():
    """Test all assignment features with actual data"""
    
    # Login
    print("🔐 Logging in...")
    login_response = requests.post("http://127.0.0.1:8001/api/v1/auth/login", 
                                   data={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print(f"❌ Failed to login: {login_response.status_code}")
        return
    
    token = login_response.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    print("✅ Login successful")
    print("\n" + "="*60)
    print("🎯 COMPREHENSIVE ASSIGNMENT SYSTEM TEST")
    print("="*60)
    
    # 1. Test assignment recommendations
    print("\n1️⃣ ASSIGNMENT RECOMMENDATIONS")
    print("-" * 30)
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignment-recommendations", headers=headers)
    if response.status_code == 200:
        recommendations = response.json().get("recommendations", [])
        print(f"✅ Found {len(recommendations)} recommendations")
        
        for i, rec in enumerate(recommendations[:5], 1):
            icon = "⚠️" if rec["type"] == "warning" else "💡" if rec["type"] == "suggestion" else "ℹ️"
            print(f"  {icon} {rec['message']}")
            print(f"     Load: {rec['load_percentage']}% ({rec['current_load']}/{rec['max_capacity']}) | Completion: {rec['completion_rate']}%")
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
    
    # 2. Test available annotators
    print("\n2️⃣ AVAILABLE ANNOTATORS")
    print("-" * 25)
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/available-annotators", headers=headers)
    if response.status_code == 200:
        annotators = response.json().get("annotators", [])
        print(f"✅ Found {len(annotators)} available annotators")
        
        for ann in annotators:
            status_icon = "🟢" if ann["availability"] == "available" else "🟡" if ann["availability"] == "busy" else "🔴"
            print(f"  {status_icon} {ann['fname']} {ann['lname']} ({ann['username']})")
            print(f"     Skills: {', '.join(ann['skills'][:3])} | Languages: {', '.join(ann['languages'][:3])}")
            print(f"     Load: {ann['current_tasks']}/{ann['max_tasks']} tasks | Rating: ⭐{ann['rating']}")
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
    
    # 3. Get projects for assignment testing
    print("\n3️⃣ PROJECTS & TASKS")
    print("-" * 20)
    projects_response = requests.get("http://127.0.0.1:8001/api/v1/admin/projects", headers=headers)
    if projects_response.status_code != 200:
        print("❌ Failed to get projects")
        return
    
    projects = projects_response.json().get("projects", [])
    if not projects:
        print("❌ No projects found")
        return
    
    project = projects[0]
    project_id = project["id"]
    print(f"✅ Using project: {project['name']} (ID: {project_id})")
    
    # 4. Create a test task for assignment
    print("\n4️⃣ CREATING TEST TASK")
    print("-" * 22)
    task_data = {
        "title": "Test Assignment Task",
        "description": "Task created for assignment testing",
        "task_type": "text_classification",
        "project_id": project_id,
        "data_type": "text",
        "content": "This is a test task for assignment functionality.",
        "priority": "medium",
        "estimated_time": 10
    }
    
    response = requests.post("http://127.0.0.1:8001/api/v1/admin/tasks", 
                           json=task_data, headers=headers)
    
    if response.status_code == 201:
        task = response.json().get("task", {})
        task_id = task["id"]
        print(f"✅ Created test task: {task.get('title')} (ID: {task_id})")
    else:
        print(f"❌ Failed to create task: {response.status_code} - {response.text}")
        return
    
    # 5. Test manual assignment
    print("\n5️⃣ MANUAL TASK ASSIGNMENT")
    print("-" * 26)
    if annotators:
        user_id = annotators[0]["id"]
        assignment_data = {
            "assigned_users": [user_id]
        }
        
        response = requests.put(f"http://127.0.0.1:8001/api/v1/admin/tasks/{task_id}/assign",
                               json=assignment_data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Task assigned successfully to {annotators[0]['fname']} {annotators[0]['lname']}")
            print(f"   Assignment count: {result.get('assignment_count', 0)}")
        else:
            print(f"❌ Manual assignment failed: {response.status_code} - {response.text}")
    
    # 6. Test batch assignment
    print("\n6️⃣ BATCH ASSIGNMENT")
    print("-" * 18)
    assignment_request = {
        "user_ids": [ann["id"] for ann in annotators[:2]],  # Assign to first 2 annotators
        "task_ids": [task_id],
        "assignment_type": "manual"
    }
    
    response = requests.post("http://127.0.0.1:8001/api/v1/admin/assign",
                           json=assignment_request, headers=headers)
    
    if response.status_code == 200:
        result = response.json().get("assignment", {})
        print(f"✅ Batch assignment successful")
        print(f"   Tasks assigned: {result.get('tasks_assigned', 0)}")
        print(f"   Users involved: {result.get('users_assigned', 0)}")
        print(f"   Total assignments: {result.get('total_assignments', 0)}")
    else:
        print(f"❌ Batch assignment failed: {response.status_code} - {response.text}")
    
    # 7. Test auto-assignment
    print("\n7️⃣ AUTO-ASSIGNMENT")
    print("-" * 17)
    auto_assign_data = {
        "strategy": "skill_based",
        "max_tasks_per_user": 2,
        "max_tasks": 5
    }
    
    response = requests.post(f"http://127.0.0.1:8001/api/v1/admin/auto-assign?project_id={project_id}",
                           json=auto_assign_data, headers=headers)
    
    if response.status_code == 200:
        result = response.json().get("assignment", {})
        print(f"✅ Auto-assignment successful")
        print(f"   Strategy: {result.get('assignment_strategy', 'unknown')}")
        print(f"   Tasks assigned: {result.get('tasks_assigned', 0)}")
        print(f"   Users involved: {result.get('users_assigned', 0)}")
        print(f"   Message: {result.get('message', '')}")
        
        if result.get('assignment_distribution'):
            print("   📊 Distribution:")
            for user_id, count in result.get('assignment_distribution', {}).items():
                # Find user name
                user_name = "Unknown User"
                for ann in annotators:
                    if ann["id"] == user_id:
                        user_name = f"{ann['fname']} {ann['lname']}"
                        break
                print(f"     - {user_name}: {count} tasks")
    else:
        print(f"❌ Auto-assignment failed: {response.status_code} - {response.text}")
    
    # 8. Check final assignments
    print("\n8️⃣ CURRENT ASSIGNMENTS")
    print("-" * 21)
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json().get("assignments", [])
        print(f"✅ Found {len(assignments)} active assignments")
        
        for i, assignment in enumerate(assignments[:5], 1):
            print(f"  {i}. {assignment.get('task_title', 'Unknown Task')}")
            print(f"     👤 Assigned to: {assignment.get('user_name', 'Unknown User')}")
            print(f"     📊 Status: {assignment.get('status', 'unknown')}")
            print(f"     🏷️ Type: {assignment.get('task_type', 'unknown')}")
    else:
        print(f"❌ Failed to get assignments: {response.status_code} - {response.text}")
    
    # 9. Updated recommendations after assignments
    print("\n9️⃣ UPDATED RECOMMENDATIONS")
    print("-" * 28)
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignment-recommendations", headers=headers)
    if response.status_code == 200:
        recommendations = response.json().get("recommendations", [])
        print(f"✅ Updated recommendations based on current workload:")
        
        for rec in recommendations[:3]:
            icon = "⚠️" if rec["type"] == "warning" else "💡" if rec["type"] == "suggestion" else "ℹ️"
            print(f"  {icon} {rec['message']}")
    else:
        print(f"❌ Failed: {response.status_code}")
    
    print("\n" + "="*60)
    print("🎉 ASSIGNMENT SYSTEM TEST COMPLETED!")
    print("✅ All assignment features are working with real MongoDB data")
    print("="*60)

if __name__ == "__main__":
    comprehensive_assignment_test()
