from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Blog, Owner, Upvote
from django.http import JsonResponse


class SearchBlogView(APIView):
    """
    API endpoint for searching blog posts
    """
    permission_classes = []  # Allow unauthenticated access
    
    def get(self, request):
        try:
            search_query = request.GET.get('q', '').strip()
            username = request.GET.get('username', '').strip()
            
            print(f"[SEARCH] Query: '{search_query}', User: '{username}'")
            
            if not search_query:
                print("[SEARCH] Empty query - returning 400")
                return Response(
                    {'error': 'Search query is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Search blogs by content or author username
            blogs = Blog.objects.filter(
                Q(content__icontains=search_query) |
                Q(author__username__icontains=search_query)
            ).order_by('-post_date', '-post_time')[:50]  # Limit to 50 results
            
            print(f"[SEARCH] Found {blogs.count()} blogs matching query")
            
            blogs_data = []
            
            for blog in blogs:
                try:
                    author = Owner.objects.get(username=blog.author)
                    
                    # Check if current user has upvoted
                    is_upvoted = 0
                    if username:
                        try:
                            current_user = Owner.objects.get(username=username)
                            is_upvoted = 1 if Upvote.objects.filter(
                                blogid=blog.blogid,
                                Username=current_user
                            ).exists() else 0
                        except Owner.DoesNotExist:
                            pass
                    
                    # Build blog data with safe attribute access
                    try:
                        author_img = author.p_image.url if (author.p_image and hasattr(author.p_image, 'url')) else '/media/image/default.jpeg'
                    except:
                        author_img = '/media/image/default.jpeg'
                    
                    try:
                        blog_img = blog.blog_img.url if (blog.blog_img and hasattr(blog.blog_img, 'url')) else None
                    except:
                        blog_img = None
                    
                    blog_data = {
                        'id': blog.blogid,
                        'author': author.username,
                        'author_img': author_img,
                        'content': blog.content,
                        'post_date': str(blog.post_date),
                        'post_time': str(blog.post_time),
                        'blog_img': blog_img,
                        'upvote': Upvote.objects.filter(blogid=blog.blogid).count(),
                        'is_upvoted': is_upvoted,
                        'comments': 0,
                        'shares': 0
                    }
                    blogs_data.append(blog_data)
                except Owner.DoesNotExist:
                    continue
            
            print(f"[SEARCH] Returning {len(blogs_data)} formatted posts")
            return JsonResponse(blogs_data, safe=False, status=status.HTTP_200_OK)
            
        except Exception as e:
            print(f"[SEARCH] ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
