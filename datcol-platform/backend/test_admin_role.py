import asyncio
from app.schemas.user import User, UserRole
from app.core.database import init_db

async def test_admin_role():
    await init_db()
    
    # Find the admin user
    admin_user = await User.find_one(User.username == "admin")
    if admin_user:
        print(f"Admin user found: {admin_user.username}")
        print(f"Raw roles: {admin_user.role}")
        print(f"Role types: {[type(role) for role in admin_user.role]}")
        
        # Test the role conversion (old way)
        user_roles_old = [str(role) for role in admin_user.role] if admin_user.role else []
        print(f"Converted roles (old way): {user_roles_old}")
        print(f"Is 'admin' in converted roles (old way): {'admin' in user_roles_old}")
        
        # Test the role conversion (new way)
        user_roles_new = []
        if admin_user.role:
            for role in admin_user.role:
                if hasattr(role, 'value'):
                    user_roles_new.append(role.value)
                else:
                    user_roles_new.append(str(role))
        print(f"Converted roles (new way): {user_roles_new}")
        print(f"Is 'admin' in converted roles (new way): {'admin' in user_roles_new}")
        
        # Test direct comparison
        print(f"First role: {admin_user.role[0] if admin_user.role else 'None'}")
        print(f"First role == UserRole.ADMIN: {admin_user.role[0] == UserRole.ADMIN if admin_user.role else False}")
        print(f"str(first role): {str(admin_user.role[0]) if admin_user.role else 'None'}")
        
    else:
        print("Admin user not found!")

if __name__ == "__main__":
    asyncio.run(test_admin_role())
