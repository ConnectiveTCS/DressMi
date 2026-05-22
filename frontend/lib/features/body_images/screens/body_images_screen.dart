import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cached_network_image/cached_network_image.dart';

import '../../../core/api/api_client.dart';

class BodyImage {
  const BodyImage({
    required this.id,
    required this.label,
    required this.validationStatus,
    this.presignedUrl,
    required this.createdAt,
  });

  final String id;
  final String label;
  final String validationStatus;
  final String? presignedUrl;
  final DateTime createdAt;

  factory BodyImage.fromJson(Map<String, dynamic> json) => BodyImage(
        id: json['id'] as String,
        label: (json['label'] as String?) ?? '',
        validationStatus: json['validation_status'] as String,
        presignedUrl: json['presigned_url'] as String?,
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}

class BodyImagesNotifier extends AsyncNotifier<List<BodyImage>> {
  @override
  Future<List<BodyImage>> build() => _fetch();

  Future<List<BodyImage>> _fetch() async {
    final resp = await ApiClient.instance.dio.get('/body-images/');
    return (resp.data as List)
        .map((e) => BodyImage.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> refresh() async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(_fetch);
  }
}

final bodyImagesProvider =
    AsyncNotifierProvider<BodyImagesNotifier, List<BodyImage>>(BodyImagesNotifier.new);

class BodyImagesScreen extends ConsumerWidget {
  const BodyImagesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final imagesAsync = ref.watch(bodyImagesProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Body Images')),
      floatingActionButton: FloatingActionButton.extended(
        icon: const Icon(Icons.add_a_photo),
        label: const Text('Add Photo'),
        onPressed: () => _showConsentAndUpload(context, ref),
      ),
      body: imagesAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Error: $e')),
        data: (images) => images.isEmpty
            ? const Center(
                child: Text(
                  'No body images yet.\nAdd a full-body photo to get started.',
                  textAlign: TextAlign.center,
                ),
              )
            : ListView.builder(
                padding: const EdgeInsets.all(12),
                itemCount: images.length,
                itemBuilder: (context, index) => _BodyImageTile(image: images[index]),
              ),
      ),
    );
  }

  void _showConsentAndUpload(BuildContext context, WidgetRef ref) {
    // NFR12: Show consent before first body image upload
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Privacy Notice'),
        content: const Text(
          'Your body image will be stored securely and used only for AI outfit previews. '
          'You can delete it at any time.\n\nDo you consent to storing this image?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () {
              Navigator.pop(context);
              // TODO: Implement image picker upload flow
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('Upload body image — coming soon')),
              );
            },
            child: const Text('I Consent'),
          ),
        ],
      ),
    );
  }
}

class _BodyImageTile extends StatelessWidget {
  const _BodyImageTile({required this.image});
  final BodyImage image;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: image.presignedUrl != null
            ? ClipRRect(
                borderRadius: BorderRadius.circular(4),
                child: CachedNetworkImage(
                  imageUrl: image.presignedUrl!,
                  width: 56,
                  height: 56,
                  fit: BoxFit.cover,
                ),
              )
            : const Icon(Icons.person_outline, size: 40),
        title: Text(image.label.isEmpty ? 'Body Photo' : image.label),
        subtitle: Text(image.validationStatus),
        trailing: image.validationStatus == 'valid'
            ? const Icon(Icons.check_circle, color: Colors.green)
            : const Icon(Icons.pending, color: Colors.orange),
      ),
    );
  }
}
