<?php
/**
 * Hearth Wisdom — child theme of Twenty Twenty-Five.
 *
 * @package Hearth Wisdom
 */

defined( 'ABSPATH' ) || exit;

/**
 * Fonts are self-hosted: see theme.json > typography > fontFamilies > fontFace (assets/fonts).
 */

/**
 * Child stylesheet — loaded on the front end and inside the block editor.
 */
function hearthwisdom_enqueue_assets() {
	wp_enqueue_style(
		'hearth-wisdom-style',
		get_stylesheet_uri(),
		array(),
		wp_get_theme()->get( 'Version' )
	);
}
add_action( 'enqueue_block_assets', 'hearthwisdom_enqueue_assets' );

/**
 * Pattern category for article components.
 */
function hearthwisdom_pattern_categories() {
	register_block_pattern_category(
		'hearth-wisdom',
		array(
			'label'       => __( 'Hearth Wisdom', 'hearth-wisdom' ),
			'description' => __( 'Article components for Hearth Wisdom posts.', 'hearth-wisdom' ),
		)
	);
}
add_action( 'init', 'hearthwisdom_pattern_categories' );

/**
 * Key verse shown in the article hero (e.g. "Matthew 25:14–30").
 * Edited in the post sidebar (Custom Fields) and bound into the template.
 */
function hearthwisdom_register_meta() {
	register_post_meta(
		'post',
		'hw_verse',
		array(
			'type'          => 'string',
			'single'        => true,
			'show_in_rest'  => true,
			'auth_callback' => function () {
				return current_user_can( 'edit_posts' );
			},
		)
	);
}
add_action( 'init', 'hearthwisdom_register_meta' );
