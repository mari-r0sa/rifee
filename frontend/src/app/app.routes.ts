import { Routes } from '@angular/router';
import { adminGuard, authGuard } from './auth.guard';
import { LoginComponent } from './pages/login.component';
import { CadastroComponent } from './pages/cadastro.component';
import { NumerosComponent } from './pages/numeros.component';
import { AdminComponent } from './pages/admin.component';

export const routes: Routes = [
  { path: 'login', component: LoginComponent },
  { path: 'cadastro', component: CadastroComponent },
  { path: 'numeros', component: NumerosComponent, canActivate: [authGuard] },
  { path: 'admin', component: AdminComponent, canActivate: [adminGuard] },
  { path: '', pathMatch: 'full', redirectTo: 'numeros' },
  { path: '**', redirectTo: 'numeros' },
];
