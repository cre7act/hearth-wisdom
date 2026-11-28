<?php
/**
 * Import the sample posts in content/ into a fresh WordPress (Playground).
 * Used by the local dev server and by the PR preview.
 *
 * Expects HW_CONTENT_DIR to be defined (folder with posts.json, *.html, media/).
 */
require_once '/wordpress/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/taxonomy.php';
require_once ABSPATH . 'wp-admin/includes/image.php';

$dir   = rtrim( HW_CONTENT_DIR, '/' );
$posts = json_decode( file_get_contents( "$dir/posts.json" ), true );
$media = array();

function hw_media( $dir, $key, &$media ) {
	if ( isset( $media[ $key ] ) ) {
		return $media[ $key ];
	}
	$file   = "$dir/media/$key.webp";
	$upload = wp_upload_bits( "$key.webp", null, file_get_contents( $file ) );
	$id     = wp_insert_attachment(
		array(
			'post_mime_type' => 'image/webp',
			'post_title'     => $key,
			'post_status'    => 'inherit',
		),
		$upload['file']
	);
	wp_update_attachment_metadata( $id, wp_generate_attachment_metadata( $id, $upload['file'] ) );
	return $media[ $key ] = array( 'id' => $id, 'url' => $upload['url'] );
}

foreach ( $posts as $p ) {
	$body = file_get_contents( "$dir/{$p['file']}" );
	foreach ( $p['media'] as $key ) {
		$m    = hw_media( $dir, $key, $media );
		$body = str_replace( array( "{{media:$key:id}}", "{{media:$key:url}}" ), array( $m['id'], $m['url'] ), $body );
	}
	$id = wp_insert_post(
		array(
			'post_title'    => $p['title'],
			'post_name'     => $p['slug'],
			'post_content'  => $body,
			'post_excerpt'  => $p['excerpt'],
			'post_status'   => 'publish',
			'post_date'     => $p['date'] ? $p['date'] : current_time( 'mysql' ),
			'post_category' => array( wp_create_category( $p['category'] ) ),
		)
	);
	wp_set_post_tags( $id, $p['tags'] );
	if ( $p['verse'] ) {
		update_post_meta( $id, 'hw_verse', $p['verse'] );
	}
	if ( $p['featured'] ) {
		set_post_thumbnail( $id, hw_media( $dir, $p['featured'], $media )['id'] );
	}
}

foreach ( array( 'Wisdom', 'History', 'Family', 'About' ) as $t ) {
	wp_insert_post( array( 'post_title' => $t, 'post_type' => 'page', 'post_status' => 'publish' ) );
}
wp_delete_post( 1, true ); // Hello world
wp_delete_post( 2, true ); // Sample Page
update_option( 'blogname', 'Hearth Wisdom' );
update_option( 'blogdescription', 'Wisdom for living in a money-driven world' );
global $wp_rewrite;
$wp_rewrite->set_permalink_structure( '/%postname%/' );
flush_rewrite_rules();
