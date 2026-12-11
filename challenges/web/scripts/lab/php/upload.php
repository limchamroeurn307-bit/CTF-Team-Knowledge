<?php
// 19 FILE UPLOAD: avatar upload with two weak checks.
//   1. blacklist: rejects names ending in ".php"
//   2. trusts the client-supplied Content-Type
if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !isset($_FILES['avatar'])) {
    echo '<form method="post" enctype="multipart/form-data"><input type="file" name="avatar"><button>Upload</button></form>';
    exit;
}
$f = $_FILES['avatar'];
$name = basename($f['name']);
if (preg_match('/\.php$/i', $name)) { http_response_code(400); exit("PHP files are not allowed\n"); }
if (!in_array($f['type'], ['image/png', 'image/jpeg', 'image/gif'])) { http_response_code(400); exit("Only images allowed\n"); }
move_uploaded_file($f['tmp_name'], __DIR__ . '/uploads/' . $name);
echo "Uploaded to /uploads/$name\n";
