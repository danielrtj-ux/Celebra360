"""Optional browser integration smoke test; requires playwright and Chromium."""
import base64, os, sys, tempfile, threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import make_server
from playwright.sync_api import sync_playwright
png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aSyoAAAAASUVORK5CYII=')
with tempfile.TemporaryDirectory() as temp:
    server=make_server(Path(temp),'demo-test-password',port=0,demo=True); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start(); url=f'http://127.0.0.1:{server.server_port}/'
    try:
        with sync_playwright() as p:
            browser_path=os.environ.get('CHROMIUM_PATH'); b=p.chromium.launch(**({'executable_path':browser_path} if browser_path else {})); ctx=b.new_context(viewport={'width':1440,'height':1000}); page=ctx.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url); page.get_by_label('Senha do organizador').fill('demo-test-password');page.get_by_role('button',name='Entrar no painel').click();page.get_by_role('heading',name='15 anos da Isabela').wait_for();
            out=Path(os.environ.get('SCREENSHOT_DIR',temp));out.mkdir(exist_ok=True,parents=True);page.screenshot(path=str(out/'dashboard.png'),full_page=True)
            for size in [(390,844),(768,900),(1440,1000)]:
                page.set_viewport_size({'width':size[0],'height':size[1]});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),size
            page.get_by_role('button',name='Convidados e RSVP').click();page.get_by_label('Nome ou família').fill('Convidada E2E');page.get_by_label('Grupo',exact=True).fill('Teste');page.get_by_label('Pessoas autorizadas').fill('2');page.get_by_role('button',name='Adicionar convidado').click();g=page.get_by_role('row').filter(has_text='Convidada E2E');g.wait_for(); invite=g.get_by_role('link',name='Abrir').get_attribute('href');
            guestctx=b.new_context(viewport={'width':390,'height':844});guest=guestctx.new_page();guest.on('pageerror',lambda e:errors.append(str(e)));guest.goto(invite);guest.get_by_role('heading',name='Olá, Convidada E2E!').wait_for();guest.screenshot(path=str(out/'convite.png'),full_page=True);guest.get_by_label('Quantas pessoas').fill('2');guest.get_by_role('button',name='Enviar confirmação').click();guest.get_by_text('Resposta registrada.').wait_for();
            guest.locator('#photo-input').set_input_files({'name':'teste.png','mimeType':'image/png','buffer':png});guest.get_by_role('button',name='Enviar foto',exact=True).click();guest.get_by_text('Foto enviada para aprovação.').wait_for();
            page.get_by_role('button',name='Álbum e câmera').click();page.get_by_role('button',name='Atualizar',exact=True).first.click();page.get_by_role('button',name='Aprovar',exact=True).click();page.get_by_text('Moderação atualizada.').wait_for();
            guest.reload();guest.get_by_alt_text('Foto aprovada da festa').wait_for();assert guest.locator('img').first.evaluate('(im)=>im.complete && im.naturalWidth>0');
            live=ctx.new_page();live.goto(url+'#live');live.get_by_alt_text('Memória aprovada da festa').wait_for();
            page.get_by_role('button',name='Recepção',exact=True).click();row=page.locator('.line-item').filter(has_text='Convidada E2E');row.get_by_role('button',name='Registrar chegada').click();row.get_by_text('Entrada registrada').wait_for();
            page.get_by_role('button',name='Mesas',exact=True).click();page.get_by_label('Nome da mesa').fill('Mesa E2E');page.get_by_role('button',name='Criar mesa').click();page.get_by_role('heading',name='Mesa E2E').wait_for();page.get_by_label('Convidada E2E').select_option(label='Mesa E2E (8 livres)');page.get_by_text('Distribuição atualizada.').wait_for();
            page.get_by_role('button',name='Orçamento',exact=True).click();page.get_by_label('Descrição').fill('Teste de despesa');page.get_by_label('Valor (R$)').fill('50.25');page.get_by_role('button',name='Registrar despesa').click();page.get_by_text('Teste de despesa').wait_for();
            page.get_by_role('button',name='Visão geral').click();page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(out/'mobile.png'),full_page=True);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');
            # Alpha 0.3: protected bulk import, questions, deadline and shared upload-only QR.
            page.set_viewport_size({'width':1440,'height':1000});page.get_by_role('button',name='Convidados e RSVP').click()
            page.get_by_label('Lista para importar').fill('Nome;Grupo;Limite\nFamilia E2E;Teste;2');page.get_by_role('button',name='Importar convidados').click();page.get_by_text('1 convite(s) criado(s), 0 repetido(s).').wait_for()
            page.get_by_label('Pergunta',exact=True).fill('Escolha de refeição');page.get_by_label('Resposta obrigatória').check();page.get_by_role('button',name='Adicionar pergunta').click();page.get_by_text('Pergunta adicionada.').wait_for()
            invite2=page.locator('#guest-list').get_by_role('row').filter(has_text='Familia E2E').get_by_role('link',name='Abrir').get_attribute('href');guest.goto(invite2);guest.reload();guest.get_by_label('Escolha de refeição').fill('Vegetariano');guest.get_by_role('button',name='Enviar confirmação').click();guest.get_by_text('Resposta registrada.').wait_for();guest.get_by_role('link',name='Adicionar à agenda').wait_for()
            page.get_by_role('button',name='Álbum e câmera').click();page.get_by_role('button',name='Gerar QR de envio').click();page.get_by_alt_text('QR Code para enviar fotos ao álbum').wait_for();share=page.get_by_role('link',name='Abrir teste de envio').get_attribute('href');album=guestctx.new_page();album.on('pageerror',lambda e:errors.append(str(e)));album.goto(share);album.locator('#photo-input').set_input_files({'name':'teste.png','mimeType':'image/png','buffer':png});album.get_by_role('button',name='Enviar foto',exact=True).click();album.get_by_text('Foto enviada para aprovação.').wait_for();assert album.get_by_role('heading',name='Galeria da festa').count()==0
            page.get_by_role('button',name='Pausar envios').click();page.get_by_text('Envios atualizados.').wait_for();album.reload();album.get_by_text('Envios pausados pelo organizador.').wait_for()
            # Alpha 0.5: published snapshots and individual arrival.
            page.get_by_role('button',name='Convite e site').click();page.get_by_role('button',name='Publicar versão').click();page.get_by_text('Versão publicada.').wait_for()
            page.get_by_label('Nome do evento').fill('Rascunho E2E');page.get_by_role('button',name='Salvar evento').click();page.get_by_text('Evento atualizado.').wait_for();page.get_by_text('Alterações salvas como rascunho.',exact=False).wait_for()
            guest.reload();assert guest.get_by_text('Rascunho E2E',exact=True).count()==0
            guest.get_by_label('Quantas pessoas').fill('2');guest.locator('#rsvp-members').fill('Maria E2E\nJoao E2E');guest.get_by_label('Escolha de refeição').fill('Vegetariano');guest.get_by_role('button',name='Enviar confirmação').click();guest.get_by_role('heading',name='Ingressos individuais').wait_for();assert guest.get_by_alt_text('QR Code de entrada').count()==2
            page.get_by_role('button',name='Recepção',exact=True).click();member=page.locator('.member-checkins .line-item').filter(has_text='Maria E2E');member.get_by_role('button',name='Registrar',exact=True).click();member.get_by_text('Presente',exact=True).wait_for();other=page.locator('.member-checkins .line-item').filter(has_text='Joao E2E');assert other.get_by_role('button',name='Registrar',exact=True).count()==1
            page.get_by_role('button',name='Recordações e relatório').click();page.get_by_role('heading',name='Recordação offline').wait_for();page.get_by_role('link',name='Baixar recordação (ZIP)').wait_for()
            # Alpha 0.6: expense details, partial payment, CSV and checklist.
            page.get_by_role('button',name='Orçamento',exact=True).click()
            detail=page.locator('.planning-detail').filter(has_text='Teste de despesa');detail.locator('summary').click()
            detail.get_by_label('Categoria').fill('E2E');detail.get_by_label('Orçado (R$)').fill('60.00')
            detail.get_by_label('Parcelamento opcional').fill('2027-01-10; 20.00\n2027-02-10; 30.25')
            detail.get_by_role('button',name='Salvar detalhes').click();page.get_by_text('Detalhes salvos.').wait_for()
            detail.locator('summary').click();detail.get_by_role('button',name='Marcar como pago').first.click();page.get_by_text('Pagamento atualizado.').wait_for()
            detail.locator('summary').click();assert detail.get_by_role('button',name='Desmarcar pagamento').count()==1
            with page.expect_download() as download:page.get_by_role('link',name='Exportar financeiro').click()
            assert download.value.suggested_filename=='celebra-financeiro.csv'
            page.get_by_role('button',name='Checklist',exact=True).click();page.get_by_role('button',name='Aplicar modelo').click();page.get_by_text('tarefa(s) adicionada(s).',exact=False).wait_for()
            page.get_by_text('Testar QR e telao',exact=True).wait_for()
            page.get_by_role('button',name='Aplicar modelo').click();page.get_by_text('0 tarefa(s) adicionada(s).',exact=True).wait_for()
            assert not errors,errors
            print('PASS browser: login, responsividade, convidado, RSVP, upload, moderação, galeria, telão, check-in, mesas e orçamento; nenhum pageerror.')
            b.close()
    finally:server.shutdown();server.server_close();thread.join()
