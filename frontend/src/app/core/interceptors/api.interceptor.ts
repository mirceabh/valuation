import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';
import { environment } from '../../../environments/environment';

export const apiInterceptor: HttpInterceptorFn = (req, next) => {
  const apiReq = req.url.startsWith('/api') || req.url.startsWith('/health')
    ? req.clone({ url: `${environment.apiUrl}${req.url}` })
    : req;

  return next(apiReq).pipe(
    catchError((err: HttpErrorResponse) => {
      const message = err.error?.detail ?? err.message ?? 'Unknown error';
      return throwError(() => new Error(message));
    }),
  );
};
