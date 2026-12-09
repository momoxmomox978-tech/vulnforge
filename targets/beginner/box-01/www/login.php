<?php
$error = "";
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';
    
    $conn = new mysqli("localhost", "root", "", "vulnforge_db");
    
    if ($conn->connect_error) {
        die("Connection failed: " . $conn->connect_error);
    }
    
    $query = "SELECT * FROM users WHERE username='$username' AND password='$password'";
    $result = $conn->query($query);
    
    if ($result && $result->num_rows > 0) {
        $row = $result->fetch_assoc();
        $error = "Login successful! Flag: " . $row['flag'];
    } else {
        $error = "Invalid credentials.";
    }
    $conn->close();
}
?>
<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
    <h2>Login</h2>
    <p style="color:red; font-weight:bold;"><?php echo $error; ?></p>
    <form method="POST">
        <label>Username:</label> <input type="text" name="username"><br><br>
        <label>Password:</label> <input type="password" name="password"><br><br>
        <button type="submit">Login</button>
    </form>
</body>
</html>