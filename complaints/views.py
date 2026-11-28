from django.shortcuts import render
from django.views.generic import FormView

from .forms import ComplaintForm


class ComplaintView(FormView):
    template_name = 'complaint.html'
    form_class = ComplaintForm
    extra_context = {'section': 'complaint'}

    def get_initial(self):
        # A product page passes its name: /complaint/?product=Cloud+Walker
        return {'product': self.request.GET.get('product', '')}

    def form_valid(self, form):
        context = self.get_context_data(form=self.form_class(),
                                        complaint=form.cleaned_data)
        return render(self.request, self.template_name, context)
