import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cached_network_image/cached_network_image.dart';

import '../../../core/api/api_client.dart';

class TryonPreview {
  const TryonPreview({
    required this.id,
    required this.status,
    this.previewUrl,
    required this.aiDisclaimer,
    required this.isSaved,
    required this.createdAt,
  });

  final String id;
  final String status;
  final String? previewUrl;
  final String aiDisclaimer;
  final bool isSaved;
  final DateTime createdAt;

  factory TryonPreview.fromJson(Map<String, dynamic> json) => TryonPreview(
        id: json['id'] as String,
        status: json['status'] as String,
        previewUrl: json['preview_url'] as String?,
        aiDisclaimer: json['ai_disclaimer'] as String? ?? 'AI Preview — not a guaranteed real-world representation.',
        isSaved: json['is_saved'] as bool? ?? false,
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}

class TryonNotifier extends AsyncNotifier<List<TryonPreview>> {
  @override
  Future<List<TryonPreview>> build() => _fetch();

  Future<List<TryonPreview>> _fetch() async {
    final resp = await ApiClient.instance.dio.get('/tryon/');
    return (resp.data as List).map((e) => TryonPreview.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<void> refresh() async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(_fetch);
  }

  Future<void> toggleSaved(String id, bool saved) async {
    await ApiClient.instance.dio.patch('/tryon/$id/', data: {'is_saved': saved});
    await refresh();
  }
}

final tryonProvider = AsyncNotifierProvider<TryonNotifier, List<TryonPreview>>(TryonNotifier.new);

class TryonScreen extends ConsumerWidget {
  const TryonScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final previewsAsync = ref.watch(tryonProvider);
    return Scaffold(
      appBar: AppBar(
        title: const Text('AI Try-On'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => ref.read(tryonProvider.notifier).refresh(),
          ),
        ],
      ),
      body: previewsAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Error: $e')),
        data: (previews) => previews.isEmpty
            ? const Center(child: Text('No previews yet. Use the Outfit Builder to generate one!'))
            : ListView.builder(
                padding: const EdgeInsets.all(12),
                itemCount: previews.length,
                itemBuilder: (_, index) => _PreviewCard(preview: previews[index]),
              ),
      ),
    );
  }
}

class _PreviewCard extends ConsumerWidget {
  const _PreviewCard({required this.preview});
  final TryonPreview preview;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (preview.status == 'complete' && preview.previewUrl != null)
            CachedNetworkImage(
              imageUrl: preview.previewUrl!,
              height: 300,
              fit: BoxFit.cover,
            )
          else
            Container(
              height: 200,
              color: Colors.grey.shade100,
              child: Center(
                child: preview.status == 'processing' || preview.status == 'pending'
                    ? Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const CircularProgressIndicator(),
                          const SizedBox(height: 12),
                          Text('${preview.status}...'),
                        ],
                      )
                    : const Text('Generation failed'),
              ),
            ),
          // BR7: Always show the AI disclaimer
          Container(
            color: Colors.amber.shade50,
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            child: Text(
              preview.aiDisclaimer,
              style: const TextStyle(fontSize: 11, color: Colors.brown),
            ),
          ),
          ButtonBar(
            children: [
              TextButton.icon(
                icon: Icon(preview.isSaved ? Icons.bookmark : Icons.bookmark_outline),
                label: Text(preview.isSaved ? 'Saved' : 'Save'),
                onPressed: preview.status == 'complete'
                    ? () => ref.read(tryonProvider.notifier).toggleSaved(preview.id, !preview.isSaved)
                    : null,
              ),
            ],
          ),
        ],
      ),
    );
  }
}
