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

/**
 * Share & search basics for single posts — description, Open Graph, Twitter card, Article JSON-LD.
 * So a small-group leader can pass a post around in a messenger and it shows the title,
 * key verse and cover image instead of a bare link.
 * Skipped when an SEO plugin (Yoast, Rank Math, SEOPress, AIOSEO) already prints these.
 */
function hearthwisdom_share_meta() {
	if ( ! is_singular( 'post' ) ) {
		return;
	}
	if ( defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'SEOPRESS_VERSION' ) || defined( 'AIOSEO_VERSION' ) ) {
		return;
	}

	$post_id = get_queried_object_id();
	$title   = wp_strip_all_tags( get_the_title( $post_id ) );
	$excerpt = has_excerpt( $post_id ) ? get_the_excerpt( $post_id ) : wp_trim_words( wp_strip_all_tags( get_post_field( 'post_content', $post_id ) ), 40, '…' );
	$verse   = get_post_meta( $post_id, 'hw_verse', true );
	$desc    = trim( ( $verse ? $verse . ' — ' : '' ) . $excerpt );
	$desc    = mb_substr( wp_strip_all_tags( $desc ), 0, 180 );
	$url     = get_permalink( $post_id );
	$image   = get_the_post_thumbnail_url( $post_id, 'large' );
	$site    = get_bloginfo( 'name' );
	$locale  = str_replace( '-', '_', get_bloginfo( 'language' ) );

	$tags = array(
		array( 'name', 'description', $desc ),
		array( 'property', 'og:type', 'article' ),
		array( 'property', 'og:site_name', $site ),
		array( 'property', 'og:locale', $locale ),
		array( 'property', 'og:title', $title ),
		array( 'property', 'og:description', $desc ),
		array( 'property', 'og:url', $url ),
		array( 'property', 'article:published_time', get_the_date( 'c', $post_id ) ),
		array( 'name', 'twitter:card', $image ? 'summary_large_image' : 'summary' ),
	);
	if ( $image ) {
		$tags[] = array( 'property', 'og:image', $image );
	}
	foreach ( $tags as $t ) {
		printf( '<meta %1$s="%2$s" content="%3$s" />' . "\n", $t[0], esc_attr( $t[1] ), esc_attr( $t[2] ) );
	}

	$ld = array(
		'@context'      => 'https://schema.org',
		'@type'         => 'Article',
		'headline'      => $title,
		'description'   => $desc,
		'datePublished' => get_the_date( 'c', $post_id ),
		'dateModified'  => get_the_modified_date( 'c', $post_id ),
		'mainEntityOfPage' => $url,
		'publisher'     => array( '@type' => 'Organization', 'name' => $site ),
	);
	if ( $image ) {
		$ld['image'] = $image;
	}
	echo '<script type="application/ld+json">' . wp_json_encode( $ld, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG ) . '</script>' . "\n";
}
add_action( 'wp_head', 'hearthwisdom_share_meta', 5 );
