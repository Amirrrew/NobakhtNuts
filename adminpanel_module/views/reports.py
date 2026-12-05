from itertools import product

from django.http import JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from order_module.models import Stock_doctument
from product_module.models import Product
from product_module.views import search_product_queryset
from utils.my_decorators import permission_checker_decorator_factory


@method_decorator(permission_checker_decorator_factory() ,name='dispatch')
class Kardex(TemplateView):
    template_name = 'adminpanel_module/product_kardex/kardex_base.html'

    def get_context_data(self, **kwargs):
        context = super(Kardex ,self).get_context_data(**kwargs)
        context['edit_view'] =True
        context['products'] = Product.objects.prefetch_related('product_image').only(
            'pk' ,'title' ,'price'
        ).filter(is_active=True ,is_deleted=False).order_by('-created_at')
        return context

@permission_checker_decorator_factory({'permission': 'admin_index'})
def Kardex_product_search(request):
    q = request.GET.get('q')
    search_results = search_product_queryset(q)
    html = render_to_string(
        'adminpanel_module/product_kardex/product_search/kardex_product_search_partial.html',
        {'products': search_results},
        request=request
    )

    return JsonResponse({
        'html': html,
        'data_length': search_results.values('id').count()
    })

@permission_checker_decorator_factory({'permission': 'admin_index'})
def Get_kardex_records(request):
    product_id = request.GET.get('q')
    product = Product.objects.filter(id=product_id).only('title' ,'id').first()
    search_results = Stock_doctument.objects.filter(product_id=product.id)
    html = render_to_string(
        'adminpanel_module/product_kardex/table_components/kardex_table_partial.html',
        {
            'kardex_records': search_results ,
        },
        request=request
    )

    return JsonResponse({
        'html': html,
        'product_title': product.title,
        'data_length': search_results.values('id').count()
    })