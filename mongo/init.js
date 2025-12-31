db = db.getSiblingDB("test_db");

db.users.insertMany([
    {
        username: "admin",
        password: "admin123",
        age: 40,
        email: "admin@example.com",
        role: "admin",
        is_superuser: true
    },
    {
        username: "alice",
        password: "password1",
        age: 25,
        email: "alice@example.com",
        role: "user",
        bio: "Hi, I'm Alice"
    },
    {
        username: "bob",
        password: "password2",
        age: 30,
        email: "bob@example.com",
        role: "user",
        bio: "Bob here"
    }
]);
