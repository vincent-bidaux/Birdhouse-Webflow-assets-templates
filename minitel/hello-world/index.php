<?php
/**
 * Hello World — service Minitel pour la passerelle MiniPavi.
 *
 * Version "à la main" (sans la lib MiniPaviCli) pour montrer le protocole brut.
 * Déployable sur n'importe quel hébergeur PHP. MiniPavi appelle cette URL et
 * reçoit en retour une réponse JSON contenant la page Vidéotex en base64.
 *
 * Réponse attendue par MiniPavi : voir ../docs/01-minipavi-protocole.md
 */

header('Content-Type: application/json; charset=utf-8');

// --- Lecture de la requête entrante de MiniPavi (PAVI) --------------------
// MiniPavi transmet un JSON. Selon la config, il arrive en POST (php://input)
// ou en paramètre. On gère les deux pour être robuste.
$brut = file_get_contents('php://input');
if ($brut === '' || $brut === false) {
    $brut = $_REQUEST['json'] ?? ($_REQUEST['PAVI'] ?? '');
}
$in   = json_decode($brut, true) ?: [];
$pavi = $in['PAVI'] ?? [];
$fctn = $pavi['fctn'] ?? '';
// (Pour ce Hello World on ignore les saisies : on réaffiche toujours la page.)

// --- Construction de la page Vidéotex ------------------------------------
// On réutilise le .vdt généré par tools/videotex.py s'il est présent,
// sinon on construit une page minimale en PHP.
$vdtFile = __DIR__ . '/hello.vdt';
if (is_readable($vdtFile)) {
    $vdt = file_get_contents($vdtFile);
} else {
    $ESC = "\x1b";
    $vdt  = "\x0c";                                  // FF : efface l'écran
    $vdt .= "\x1f" . chr(0x40 + 12) . chr(0x40 + 15); // US : ligne 12, col 15
    $vdt .= $ESC . "\x43" . $ESC . "\x4f";            // jaune + double taille
    $vdt .= "HELLO WORLD";
}

// --- Réponse au format MiniPavi ------------------------------------------
$reponse = [
    'version'    => '1.0',
    'content'    => base64_encode($vdt),   // IMPORTANT : Vidéotex encodé en base64
    'context'    => '',
    'echo'       => 'off',
    'next'       => '',                     // pas d'étape suivante (page unique)
    'directcall' => 'no',
];

echo json_encode($reponse);
