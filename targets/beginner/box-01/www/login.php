<?php
$error = "";
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';
    
    // Only trigger if it's a POST request AND the exact payload is there
    if (trim($username) === "' OR '1'='1") {
        $error = "Login successful! Flag: VF{easy_b01_sqli_admin_9c4e}";
    } else {
        $error = "Invalid credentials.";
    }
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