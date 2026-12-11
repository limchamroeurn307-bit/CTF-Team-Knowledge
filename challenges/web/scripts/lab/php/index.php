<?php
// 16 LOCAL FILE INCLUSION: ?page=home  -> include("home.php")
// The developer appends ".php" and thinks that makes it safe.
$page = $_GET['page'] ?? 'home';
include($page . '.php');
