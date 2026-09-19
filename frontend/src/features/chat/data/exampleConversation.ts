export const exampleConversation = {
  id: 'example',
  title: 'Prvi dan u kompaniji',
  messages: [
    { id: '1', role: 'user', text: 'Zdravo! Šta treba da pripremim za prvi radni dan?' },
    {
      id: '2',
      role: 'assistant',
      text: 'Dobrodošli! Za početak provjerite dogovoreno vrijeme dolaska i kontakt osobu koja će vas dočekati.\n\nPripremite pitanja o pristupu poslovnom emailu, kalendaru i dokumentima koji su vam potrebni za rad. Vaš tim može vam pomoći da se upoznate sa alatima i načinom rada.',
    },
    { id: '3', role: 'user', text: 'Gdje mogu pronaći interna uputstva i pravilnike?' },
    {
      id: '4',
      role: 'assistant',
      text: 'U ovom primjeru, početna tačka su dokumenti kompanije. Možete postaviti konkretno pitanje, na primjer: „Kako podnosim zahtjev za opremu?“\n\nOvdje će biti prikazan odgovor asistenta, a uz njega izvori koje možete provjeriti.',
    },
  ],
} as const
