<?php
// Router for `php -S 127.0.0.1:5007 router.php`.
// Mimics a common Apache misconfiguration:
//   AddHandler application/x-httpd-php .php .phtml .php5
// so uploaded .phtml files execute as PHP.
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$file = __DIR__ . $path;
if (preg_match('/\.(phtml|php5)$/', $path) && is_file($file)) {
    include $file;
    return true;
}
return false;   // let the built-in server handle everything else normally
