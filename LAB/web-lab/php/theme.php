<?php
// 17 REMOTE FILE INCLUSION: ?skin=<url of a theme file>
// Server runs with allow_url_include=On (the misconfiguration this demo needs).
$skin = $_GET['skin'] ?? 'default_skin.txt';
include($skin);
