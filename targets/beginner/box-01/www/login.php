<?php
$error = "";
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';

    $db_host = getenv('DB_HOST') ?: '127.0.0.1';
    $db_user = getenv('DB_USER') ?: 'vulnforge_app';
    $db_pass = getenv('DB_PASS') ?: 'vulnforge_app_password';
    $db_name = getenv('DB_NAME') ?: 'vulnforge_db';
    $conn = new mysqli($db_host, $db_user, $db_pass, $db_name);
    if ($conn->connect_error) {
        $error = "Database connection error.";
    } else {
        $query = "SELECT flag FROM users WHERE username='$username' AND password='$password'";
        try {
            $result = $conn->query($query);
            if ($result && $result->num_rows > 0) {
                $row = $result->fetch_assoc();
                $error = "Login successful! Flag: " . $row['flag'];
            } else {
                $error = "Invalid credentials.";
            }
        } catch (mysqli_sql_exception $e) {
            $error = "SQL syntax error.";
        }
        $conn->close();
    }
}
?>
<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
    <h2>Login</h2>
    <p style="color:red; font-weight:bold;"><?php echo htmlspecialchars($error, ENT_QUOTES, 'UTF-8'); ?></p>
    <form method="POST">
        <label>Username:</label> <input type="text" name="username"><br><br>
        <label>Password:</label> <input type="password" name="password"><br><br>
        <button type="submit">Login</button>
    </form>
</body>
</html>
